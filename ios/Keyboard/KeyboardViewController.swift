import UIKit

final class KeyboardViewController: UIInputViewController {
    private var session = TypingSession()
    private var importedText = ""
    private var timer: Timer?
    private var targetDocument: UUID?
    private let status = UILabel()
    private let preview = UILabel()
    private let mode = UISegmentedControl(items: ["单行", "多行（仅多行框）"])
    private let speed = UISlider()
    private let speedLabel = UILabel()
    private let start = UIButton(type: .system)

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .secondarySystemBackground
        status.numberOfLines = 2
        status.font = .preferredFont(forTextStyle: .footnote)
        status.text = "先导入文稿，再开始；默认输入全文。"
        preview.numberOfLines = 2
        preview.font = .preferredFont(forTextStyle: .footnote)
        preview.textColor = .secondaryLabel
        preview.text = "导入的文字会显示在这里。"
        mode.selectedSegmentIndex = 0
        mode.addTarget(self, action: #selector(modeChanged), for: .valueChanged)
        speed.minimumValue = 50
        speed.maximumValue = 1000
        speed.value = 120
        speed.addTarget(self, action: #selector(speedChanged), for: .valueChanged)
        speedLabel.text = "间隔 120 毫秒/字"
        speedLabel.font = .preferredFont(forTextStyle: .footnote)
        start.setTitle("开始 / 继续", for: .normal)
        start.addTarget(self, action: #selector(toggleTyping), for: .touchUpInside)
        let importButton = makeButton("导入文稿", action: #selector(importDraft))
        let reset = makeButton("从头重置", action: #selector(resetProgress))
        let globe = UIButton(type: .system)
        globe.setTitle("🌐 切换键盘", for: .normal)
        globe.addTarget(self, action: #selector(handleInputModeList(from:with:)), for: .allTouchEvents)
        let controls = UIStackView(arrangedSubviews: [importButton, start, reset])
        controls.distribution = .fillEqually
        controls.spacing = 8
        let stack = UIStackView(arrangedSubviews: [status, preview, mode, speedLabel, speed, controls, globe])
        stack.axis = .vertical
        stack.spacing = 10
        stack.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.leadingAnchor.constraint(equalTo: view.leadingAnchor, constant: 12),
            stack.trailingAnchor.constraint(equalTo: view.trailingAnchor, constant: -12),
            stack.topAnchor.constraint(equalTo: view.topAnchor, constant: 12),
            stack.bottomAnchor.constraint(lessThanOrEqualTo: view.safeAreaLayoutGuide.bottomAnchor, constant: -8),
            controls.heightAnchor.constraint(equalToConstant: 44),
            globe.heightAnchor.constraint(equalToConstant: 36)
        ])
        let height = view.heightAnchor.constraint(equalToConstant: 340)
        height.priority = .defaultHigh
        height.isActive = true
    }

    private func makeButton(_ title: String, action: Selector) -> UIButton {
        let button = UIButton(type: .system)
        button.setTitle(title, for: .normal)
        button.addTarget(self, action: action, for: .touchUpInside)
        return button
    }

    @objc private func importDraft() {
        pause()
        guard hasFullAccess else {
            status.text = "从剪贴板导入需在键盘设置开启“允许完全访问”；请仅在愿意授予权限时开启。"
            return
        }
        guard let text = UIPasteboard.general.string, !text.isEmpty else {
            status.text = "剪贴板没有文字。请先在文稿 App 或备忘录复制文字。"
            return
        }
        importedText = text
        session.load(text, multiline: mode.selectedSegmentIndex == 1)
        preview.text = String(text.prefix(100))
        updateProgress("已导入，尚未输入")
    }

    @objc private func toggleTyping() {
        if timer != nil { pause(); updateProgress("已暂停"); return }
        guard !session.finished else {
            status.text = session.count == 0 ? "请先导入文稿。" : "全文已发送；需要重复输入时请点“从头重置”。"
            return
        }
        targetDocument = textDocumentProxy.documentIdentifier
        start.setTitle("暂停", for: .normal)
        let nextTimer = Timer(timeInterval: Double(speed.value) / 1000,
                              target: self, selector: #selector(tick), userInfo: nil, repeats: true)
        timer = nextTimer
        RunLoop.main.add(nextTimer, forMode: .common)
        updateProgress("正在输入")
    }

    @objc private func tick() {
        guard targetDocument == textDocumentProxy.documentIdentifier else {
            pause(); updateProgress("输入位置已更换，已暂停"); return
        }
        guard let character = session.current else {
            pause(); updateProgress("全文发送完毕，请核对实际文字"); return
        }
        textDocumentProxy.insertText(character)
        session.advance()
        if session.finished { pause(); updateProgress("全文发送完毕，请核对实际文字") }
        else { updateProgress("正在输入") }
    }

    private func pause() {
        timer?.invalidate()
        timer = nil
        targetDocument = nil
        start.setTitle("开始 / 继续", for: .normal)
    }

    private func updateProgress(_ message: String) {
        status.text = "\(message)：已发送 \(session.position) / \(session.count) 字"
    }

    @objc private func modeChanged() {
        pause()
        session.load(importedText, multiline: mode.selectedSegmentIndex == 1)
        updateProgress("场景已改变，进度从头开始")
    }
    @objc private func speedChanged() {
        pause()
        speedLabel.text = "间隔 \(Int(speed.value)) 毫秒/字（已暂停）"
    }
    @objc private func resetProgress() {
        pause(); session.reset(); updateProgress("已重置，下次从头开始")
    }
    override func viewWillDisappear(_ animated: Bool) {
        pause()
        super.viewWillDisappear(animated)
    }
    override func textDidChange(_ textInput: UITextInput?) {
        super.textDidChange(textInput)
        if timer != nil && targetDocument != textDocumentProxy.documentIdentifier {
            pause(); updateProgress("输入框已更换，已暂停")
        }
    }
    deinit { timer?.invalidate() }
}
