# iPhone 自定义键盘原型

这是独立的 SwiftUI App + UIKit Keyboard Extension 原型，面向 iOS 16+。不是已上架 App，也不是可直接安装的 IPA。尚未完成 iPhone 真机测试，不承诺智慧树、知到或其他 App 接收输入。

## 预期使用流程

1. 在主 App 准备文稿，点击“复制文稿”。也可直接在备忘录复制自己的文稿。
2. 在 iPhone 设置 → 通用 → 键盘 → 键盘 → 添加新键盘，启用“逐字输入”。
3. 从剪贴板导入要求在该键盘设置中手动开启“允许完全访问”。这会扩大键盘的系统权限；原型本身没有网络代码、服务器、遥测或自动读取剪贴板的逻辑。只有点“导入文稿”才会读取剪贴板。
4. 在目标输入框长按地球键，切换到本键盘，导入文稿后点击“开始”。
5. 可以暂停、继续、调速、重置进度；默认输入全文。关闭或切走键盘会暂停，扩展被系统回收后不保证保留文稿或进度。

主 App 文稿当前只保留在内存。键盘中的进度表示已调用插入接口，不能证明目标 App 完整接收；继续前请核对并放好光标。多行模式发送换行，某些应用可能将它解释为发送或提交，先用短文字验证。

## 编译

需要 Mac、Xcode 和 [XcodeGen](https://github.com/yonaskolb/XcodeGen)。

```sh
brew install xcodegen
cd ios
swift test
xcodegen generate
open TypeTextHelper.xcodeproj
```

GitHub 的 `iPhone keyboard prototype checks` 工作流会在云端 Mac 检查逻辑与模拟器编译。生成的 ZIP **只供模拟器使用，不能装到 iPhone**。

## 真机安装的下一步

必须为主 App 和键盘扩展选择自己的签名 Team，设置自己的唯一 Bundle Identifier，并完成设备签名或分发配置。使用 Xcode 在自己的设备上测试，可以从免费的 Apple Account / Personal Team 路径开始，具体能力与有效期以 Apple 当时规则为准；TestFlight 和 App Store 分发需要相应开发者计划与审核。

只有 Windows、没有 Mac 和开发者分发条件时，本工程暂时不能变成可直接点开安装的 iPhone App。没有配置签名，不生成“可安装 IPA”，也不把网页桌面快捷方式当作跨 App 自动输入功能。

## 平台限制与参考

部分 App 会禁止第三方键盘；密码框和部分电话输入框会切回系统键盘。不能在后台控制其他 App，输入时必须保持本键盘可见。移动同一输入框内的光标无法可靠识别。

- [Apple 自定义键盘说明](https://developer.apple.com/library/archive/documentation/General/Conceptual/ExtensibilityPG/CustomKeyboard.html)
- [UITextDocumentProxy](https://developer.apple.com/documentation/uikit/uitextdocumentproxy)
- [Apple 开发者账号说明](https://developer.apple.com/help/account/basics/about-your-developer-account)

沿用项目根目录的 MIT 许可证。本目录和模拟器构建不包含任何私人文稿、苹果账号、证书或私钥。
