import ctypes
import sys
import json
from ctypes import wintypes
from pathlib import Path
import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


if sys.platform != 'win32':
    raise SystemExit('Type Text Helper currently supports Windows only.')

VERSION = '0.2.0'


def prepare_text(text, multiline=False):
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return ''.join(('\n' if multiline else ' ') if ch == '\n' else '    ' if ch == '\t' else ch
                   for ch in text if ch in '\n\t' or (ord(ch) >= 32 and ord(ch) != 127))


ULONG_PTR = ctypes.c_size_t


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG),
                ('mouseData', wintypes.DWORD), ('dwFlags', wintypes.DWORD),
                ('time', wintypes.DWORD), ('dwExtraInfo', ULONG_PTR)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD),
                ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD),
                ('dwExtraInfo', ULONG_PTR)]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [('uMsg', wintypes.DWORD), ('wParamL', wintypes.WORD),
                ('wParamH', wintypes.WORD)]


class INPUTUNION(ctypes.Union):
    _fields_ = [('mi', MOUSEINPUT), ('ki', KEYBDINPUT), ('hi', HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [('type', wintypes.DWORD), ('data', INPUTUNION)]


user32 = ctypes.WinDLL('user32', use_last_error=True)
user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
user32.SendInput.restype = wintypes.UINT
user32.GetAsyncKeyState.argtypes = (ctypes.c_int,)
user32.GetAsyncKeyState.restype = ctypes.c_short
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetAncestor.argtypes = (wintypes.HWND, wintypes.UINT)
user32.GetAncestor.restype = wintypes.HWND


def unicode_inputs(char):
    encoded = char.encode('utf-16-le')
    events = []
    for offset in range(0, len(encoded), 2):
        unit = int.from_bytes(encoded[offset:offset + 2], 'little')
        for flags in (0x0004, 0x0004 | 0x0002):
            events.append(INPUT(type=1, data=INPUTUNION(
                ki=KEYBDINPUT(wScan=unit, dwFlags=flags))))
    return events


def send_char(char, multiline=False):
    if char == '\n' and multiline:
        # Soft line break used by many textareas/contenteditable editors.
        events = [INPUT(type=1, data=INPUTUNION(ki=KEYBDINPUT(wVk=key, dwFlags=flags)))
                  for key, flags in ((0x10, 0), (0x0D, 0), (0x0D, 2), (0x10, 2))]
    else:
        events = unicode_inputs(char)
    batch = (INPUT * len(events))(*events)
    if user32.SendInput(len(events), batch, ctypes.sizeof(INPUT)) != len(events):
        if char == '\n' and multiline:
            release = (INPUT * 2)(
                INPUT(type=1, data=INPUTUNION(ki=KEYBDINPUT(wVk=0x0D, dwFlags=2))),
                INPUT(type=1, data=INPUTUNION(ki=KEYBDINPUT(wVk=0x10, dwFlags=2))))
            user32.SendInput(2, release, ctypes.sizeof(INPUT))
        raise RuntimeError('系统未能输入文字。请让浏览器和本工具以普通权限运行。')


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f'逐字输入助手 {VERSION} · 网页通用版')
        self.root.geometry('760x700')
        self.root.minsize(700, 640)
        self.events = queue.Queue()
        self.cancel = threading.Event()
        self.running = False
        self.hotkey_down = False
        self.offset = 0
        self.session_key = None
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill='both', expand=True)
        ttk.Label(frame, text='把已写好的文稿逐字输入到光标所在位置', font=('Microsoft YaHei UI', 13)).pack(anchor='w')
        ttk.Label(frame, text='点击网页输入框，按 Ctrl+Alt+J 开始／暂停／继续。Esc 也可暂停。\n默认输入全文；继续前请把光标放回上次输入的末尾。').pack(anchor='w', pady=10)
        ttk.Button(frame, text='选择 TXT 文稿', command=self.load).pack(anchor='w')
        self.filename = tk.StringVar(value='尚未选择文件（也可以直接在下方编辑）')
        ttk.Label(frame, textvariable=self.filename, wraplength=560).pack(anchor='w', pady=6)
        self.text = tk.Text(frame, wrap='word', height=10, font=('Microsoft YaHei UI', 11))
        self.text.pack(fill='both', expand=True)
        self.test_only = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text='仅测试前 10 个字（可选，默认不勾选，正常输入全文）',
                        variable=self.test_only).pack(anchor='w', pady=8)
        mode_row = ttk.Frame(frame)
        mode_row.pack(fill='x')
        ttk.Label(mode_row, text='输入场景：').pack(side='left')
        self.mode = tk.StringVar(value='单行表单／聊天（换行转空格）')
        ttk.Combobox(mode_row, textvariable=self.mode, state='readonly', width=43,
                     values=('单行表单／聊天（换行转空格）',
                             '多行表单／富文本（Shift+Enter 换行）')).pack(side='left')
        ttk.Label(frame, text='多行模式会发送 Shift+Enter，请先用短文本验证目标编辑器的换行行为。',
                  wraplength=690).pack(anchor='w', pady=4)
        row = ttk.Frame(frame)
        row.pack(fill='x', pady=12)
        ttk.Label(row, text='每个字间隔（毫秒）：').pack(side='left')
        self.delay = tk.StringVar(value='100')
        ttk.Spinbox(row, from_=30, to=2000, textvariable=self.delay, width=7).pack(side='left')
        self.start_button = ttk.Button(row, text='开始（倒计时 8 秒）', command=self.start)
        self.start_button.pack(side='right')
        ttk.Button(row, text='本机自检', command=self.self_test).pack(side='right', padx=8)
        ttk.Button(frame, text='重置进度（下次从头输入）', command=self.reset).pack(anchor='w')
        self.status = tk.StringVar(value='全文模式已就绪。没有长度上限；目标输入框自身可能限制字数。')
        ttk.Label(frame, textvariable=self.status, wraplength=560).pack(anchor='w')
        self.root.protocol('WM_DELETE_WINDOW', self.close)
        self.root.after(80, self.poll)

    def self_test(self):
        if self.running:
            return
        test = tk.Toplevel(self.root)
        test.title('本机自检 · 只在此窗口输入')
        test.geometry('540x270')
        ttk.Label(test, text='点击下方按钮，工具只会在这个测试框里输入测试文字。').pack(padx=12, pady=12)
        field = tk.Text(test, width=45, height=3)
        field.pack(padx=12, pady=8)
        result = tk.StringVar(value='等待测试')
        ttk.Label(test, textvariable=result, wraplength=470).pack()
        def execute():
            own = user32.GetAncestor(test.winfo_id(), 2)
            if user32.GetForegroundWindow() != own or test.focus_get() != field:
                result.set('测试框没有获得焦点，未发送文字。请重新点击测试。')
                return
            try:
                for char in '这是本机多行输入测试123\n第二行':
                    if user32.GetForegroundWindow() != own:
                        raise RuntimeError('测试窗口失去焦点，已停止。')
                    send_char(char, True)
                test.after(250, verify)
            except Exception as exc:
                result.set(str(exc))
        def verify():
            if field.get('1.0', 'end-1c') == '这是本机多行输入测试123\n第二行':
                result.set('通过：本机中文与多行输入正常。可关闭本窗口，再验证目标编辑器。')
                self.status.set('本机自检通过。点击目标输入框，按 Ctrl+Alt+J 开始。')
            else:
                result.set('未通过：测试框未接收到完整文字。请把这个结果告诉我。')
        def begin():
            field.delete('1.0', 'end')
            field.focus_set()
            test.after(200, execute)
        ttk.Button(test, text='测试输入', command=begin).pack(pady=10)

    def load(self):
        if self.running:
            return
        name = filedialog.askopenfilename(filetypes=[('文本文件', '*.txt')])
        if not name:
            return
        try:
            raw = Path(name).read_bytes()
        except OSError as exc:
            messagebox.showerror('无法读取文件', str(exc))
            return
        for encoding in ('utf-8-sig', 'gb18030'):
            try:
                content = raw.decode(encoding)
                break
            except UnicodeDecodeError:
                pass
        else:
            messagebox.showerror('无法读取', '请将文件另存为 UTF-8 编码的 TXT。')
            return
        self.text.delete('1.0', 'end')
        self.text.insert('1.0', content)
        self.filename.set(name)

    def start(self, countdown=True):
        if self.running:
            self.cancel.set()
            return
        try:
            delay = float(self.delay.get()) / 1000
            if not 0.03 <= delay <= 2:
                raise ValueError
        except ValueError:
            messagebox.showerror('间隔不正确', '请输入 30 到 2000 之间的毫秒数。')
            return
        multiline = self.mode.get().startswith('多行')
        text = prepare_text(self.text.get('1.0', 'end-1c'), multiline)
        if not text.strip():
            messagebox.showinfo('没有内容', '先选择文稿或在预览框里填入文字。')
            return
        if self.test_only.get():
            text = text[:10]
        key = (text, multiline, self.test_only.get())
        offset = self.offset if key == self.session_key else 0
        if offset >= len(text):
            self.status.set('本次文稿已经发送完毕。若要再输一次，请先点击“重置进度”。')
            return
        own_window = user32.GetAncestor(self.root.winfo_id(), 2)
        target = None if countdown else user32.GetForegroundWindow()
        if not countdown and (not target or target == own_window):
            self.status.set('请先点击目标输入框，再按 Ctrl+Alt+J。')
            return
        self.session_key = key
        self.offset = offset
        self.running = True
        self.start_button.config(text='暂停输入')
        self.cancel.clear()
        threading.Thread(target=self.worker, args=(text, delay, own_window, target, multiline, offset), daemon=True).start()
        if countdown:
            self.root.iconify()

    def check(self, target=None):
        if self.cancel.is_set() or user32.GetAsyncKeyState(0x1B) & 0x8000:
            raise InterruptedError('已暂停，进度已保留。点回输入末尾，按 Ctrl+Alt+J 继续。')
        if target and user32.GetForegroundWindow() != target:
            # A transient null foreground handle can occur during activation.
            # Wait without sending keys; never follow focus to a different window.
            deadline = time.monotonic() + 0.5
            while user32.GetForegroundWindow() != target:
                if self.cancel.is_set() or user32.GetAsyncKeyState(0x1B) & 0x8000:
                    raise InterruptedError('已暂停，进度已保留。点回输入末尾，按 Ctrl+Alt+J 继续。')
                if time.monotonic() >= deadline:
                    raise InterruptedError('窗口已切换，输入已暂停。点回输入末尾，按 Ctrl+Alt+J 继续。')
                time.sleep(0.02)

    def pause(self, seconds, target=None):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            self.check(target)
            time.sleep(min(0.02, max(0, deadline - time.monotonic())))

    def worker(self, text, delay, own_window, target=None, multiline=False, start_index=0):
        self.offset = start_index
        try:
            if target is None:
                for remaining in range(8, 0, -1):
                    self.events.put(f'{remaining} 秒后开始，请点击目标输入框。Esc 可暂停。')
                    self.pause(1)
                target = user32.GetForegroundWindow()
            if not target or target == own_window:
                raise InterruptedError('未切换到目标窗口，已取消。请点击输入框后用 Ctrl+Alt+J 开始。')
            # Do not inject text while Ctrl/Alt/Shift or the trigger key is held.
            release_deadline = time.monotonic() + 5
            while any(user32.GetAsyncKeyState(key) & 0x8000 for key in (0x10, 0x11, 0x12, 0x4A)):
                if time.monotonic() > release_deadline:
                    raise InterruptedError('快捷键尚未松开，已取消。请短按 Ctrl+Alt+J 后松开所有键。')
                self.pause(0.02, target)
            self.pause(0.2, target)
            for index in range(start_index, len(text)):
                self.check(target)
                if multiline:
                    send_char(text[index], True)
                else:
                    send_char(text[index])
                self.offset = index + 1
                self.events.put(f'已发送 {self.offset} / {len(text)} 字。Esc 或 Ctrl+Alt+J 暂停。')
                self.pause(delay, target)
            self.events.put('全文发送完成。请核对目标框实际收到的内容，再自行保存或提交。')
        except Exception as exc:
            self.events.put(str(exc))
        finally:
            self.events.put(None)

    def poll(self):
        hotkey_now = all(user32.GetAsyncKeyState(key) & 0x8000 for key in (0x11, 0x12, 0x4A))
        if hotkey_now and not self.hotkey_down:
            self.start(countdown=False)
        self.hotkey_down = hotkey_now
        try:
            while True:
                event = self.events.get_nowait()
                if event is None:
                    self.running = False
                    self.start_button.config(text='开始／继续（8 秒）')
                else:
                    self.status.set(event)
        except queue.Empty:
            pass
        self.root.after(80, self.poll)

    def close(self):
        self.cancel.set()
        self.root.destroy()

    def reset(self):
        if self.running:
            self.status.set('请先暂停输入，再重置进度。')
            return
        self.offset = 0
        self.session_key = None
        self.status.set('进度已重置，下次从头输入。请检查目标框中是否已有重复文字。')


if __name__ == '__main__':
    if '--check' in sys.argv:
        print(json.dumps({'version': VERSION, 'input_size': ctypes.sizeof(INPUT),
                          'pointer_size': ctypes.sizeof(ctypes.c_void_p)}, ensure_ascii=False))
    elif '--smoke-test' in sys.argv:
        app = App()
        app.root.update()
        app.root.destroy()
    else:
        App().root.mainloop()
