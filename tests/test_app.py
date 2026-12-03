import ctypes
import queue
import threading
import unittest
from unittest.mock import Mock, patch

import app


class TextTests(unittest.TestCase):
    def test_controls_cannot_trigger_enter_or_tab(self):
        self.assertEqual(app.prepare_text('甲\r\n乙\t丙\r丁\x00\x1b\x7f'), '甲 乙    丙 丁')

    def test_multiline_normalizes_newlines_and_indentation(self):
        self.assertEqual(app.prepare_text('甲\r\n\r\n乙\t丙', True), '甲\n\n乙    丙')

    def test_full_article_is_not_truncated(self):
        text = '这是一篇很长的文章。' * 1000
        self.assertEqual(app.prepare_text(text), text)

    def test_multiline_sends_shift_enter_with_balanced_keyups(self):
        with patch.object(app, 'user32') as user32:
            captured = []
            def capture(count, batch, size):
                captured.extend((item.data.ki.wVk, item.data.ki.dwFlags) for item in batch)
                return count
            user32.SendInput.side_effect = capture
            app.send_char('\n', True)
            self.assertEqual(captured, [(0x10, 0), (0x0D, 0), (0x0D, 2), (0x10, 2)])

    def test_partial_newline_send_releases_shift_and_enter(self):
        with patch.object(app, 'user32') as user32:
            user32.SendInput.side_effect = [1, 2]
            with self.assertRaises(RuntimeError):
                app.send_char('\n', True)
            self.assertEqual(user32.SendInput.call_count, 2)

    def test_unicode_key_events_include_surrogate_pairs(self):
        events = app.unicode_inputs('中')
        self.assertEqual([e.data.ki.wScan for e in events], [ord('中')] * 2)
        self.assertEqual([e.data.ki.dwFlags for e in events], [4, 6])
        self.assertEqual(len(app.unicode_inputs('\U0001f600')), 4)

    def test_native_input_size(self):
        self.assertEqual(ctypes.sizeof(app.INPUT), 40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28)

    def test_partial_send_reports_error(self):
        with patch.object(app, 'user32') as user32:
            user32.SendInput.return_value = 1
            with self.assertRaises(RuntimeError):
                app.send_char('甲')


class FocusTests(unittest.TestCase):
    def setUp(self):
        self.controller = app.App.__new__(app.App)
        self.controller.cancel = threading.Event()
        self.controller.events = queue.Queue()

    def test_escape_stops_before_typing(self):
        with patch.object(app, 'user32') as user32:
            user32.GetAsyncKeyState.return_value = 0x8000
            with self.assertRaises(InterruptedError):
                self.controller.check(123)

    def test_transient_focus_loss_recovers(self):
        with patch.object(app, 'user32') as user32:
            user32.GetAsyncKeyState.return_value = 0
            user32.GetForegroundWindow.side_effect = [None, None, 123]
            self.controller.check(123)

    def test_window_switch_prevents_all_input(self):
        with patch.object(app, 'user32') as user32, patch.object(app, 'send_char') as send:
            user32.GetAsyncKeyState.return_value = 0
            user32.GetForegroundWindow.return_value = 456
            self.controller.worker('不能发送', 0.1, 999, 123)
            send.assert_not_called()

    def test_selected_window_receives_text_in_order(self):
        with patch.object(app, 'user32') as user32, patch.object(app, 'send_char') as send:
            user32.GetAsyncKeyState.return_value = 0
            user32.GetForegroundWindow.return_value = 123
            self.controller.pause = lambda duration, target=None: self.controller.check(target)
            self.controller.worker('甲乙', 0.1, 999, 123)
            self.assertEqual([c.args[0] for c in send.call_args_list], ['甲', '乙'])

    def test_pause_then_resume_does_not_repeat_sent_prefix(self):
        with patch.object(app, 'user32') as user32, patch.object(app, 'send_char') as send:
            user32.GetAsyncKeyState.return_value = 0
            user32.GetForegroundWindow.return_value = 123
            def interrupt_after_first(char):
                self.controller.cancel.set()
            send.side_effect = interrupt_after_first
            self.controller.pause = lambda duration, target=None: self.controller.check(target)
            self.controller.worker('甲乙丙', 0.1, 999, 123)
            self.assertEqual(self.controller.offset, 1)
            self.controller.cancel.clear()
            send.side_effect = None
            self.controller.worker('甲乙丙', 0.1, 999, 123, False, self.controller.offset)
            self.assertEqual([c.args[0] for c in send.call_args_list], ['甲', '乙', '丙'])
            self.assertEqual(self.controller.offset, 3)


class DefaultsTests(unittest.TestCase):
    def test_default_is_full_article_and_reset_clears_progress(self):
        controller = app.App()
        try:
            self.assertFalse(controller.test_only.get())
            controller.offset = 100
            controller.session_key = ('文稿', False, False)
            controller.reset()
            self.assertEqual(controller.offset, 0)
            self.assertIsNone(controller.session_key)
        finally:
            controller.root.destroy()


if __name__ == '__main__':
    unittest.main()
