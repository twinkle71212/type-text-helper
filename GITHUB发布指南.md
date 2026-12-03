# GitHub 发布步骤

本目录是可上传的独立项目。仓库名建议为 `type-text-helper`，简介可填写：

> Windows 模拟打字/自动打字工具：全文输入、暂停续写、多行模式。附“破解智慧树知到作业不能粘贴”相关问题说明；通用键盘模拟，平台兼容性待验证。

可选 Topics：`auto-typing`、`typing-simulator`、`simulate-typing`、`keyboard-simulation`、`text-input`、`web-forms`、`rich-text-editor`、`zhihuishu`、`zhidao`、`windows`、`python`、`tkinter`、`desktop-app`。

当前仍是 0.2.0 测试版。项目包含源码、MIT 许可证、使用说明、问题模板和发布工作流。发布前请在 Actions 确认实际检查结果。

## 一、创建自己的 GitHub 仓库

1. 在 GitHub 登录后，点击 `+` → `New repository`。
2. 仓库名填 `type-text-helper`，选择 Public 才会成为公开仓库。
3. 不要勾选自动生成 README、许可证或 .gitignore，本项目已包含这些文件。
4. 点击 Create repository，记下自己的仓库地址。

## 二、上传源码（推荐 Git）

解压本项目源码包，进入包含 `app.py`、`README.md` 的目录，在这个目录的终端执行：

```powershell
git init -b main
git add .
git commit -m "Prepare Type Text Helper 0.2.0 for open source"
git remote add origin https://github.com/YOUR_USERNAME/type-text-helper.git
git push -u origin main
```

将 `YOUR_USERNAME` 换成自己的 GitHub 用户名。这里的账号和认证由你自己完成，项目不需要保存任何 GitHub Token。

如果 Git 提示缺少身份信息，先设置**当前项目**的身份，再执行 commit。可使用自己 GitHub 邮箱设置中提供的 noreply 地址：

```powershell
git config user.name "你的 GitHub 用户名"
git config user.email "你的 GitHub noreply 邮箱"
```

已初始化的目录可从 commit 开始。源码 ZIP 不含 `.git`，解压后的副本按完整步骤操作即可。

若希望用网页上传，请解压 ZIP 并上传目录中的文件及子目录，保留 `.github`、`docs`、`examples`、`scripts`、`tests`。不要将整个源码 ZIP 当作唯一文件传到仓库里，否则首页无法直接展示源码和 README。

## 三、第一次验证 Actions

1. 推送 main 后，到 Actions 查看 Windows checks and portable build。
2. 等待 Python 3.10/3.12 的检查通过。
3. 在该工作流选择 Run workflow，手动构建一次 Windows 包。
4. 构建后下载 artifact，解压并运行程序，先自检，再用短文字测试目标编辑器。

本机检查通过不等于远程工作流通过。若远程构建失败，请保留日志用于修复，先不要公开 Release。

## 四、创建程序下载页面

在 main 检查和手动构建通过后推送版本标签：

```powershell
git tag v0.2.0
git push origin v0.2.0
```

标签必须与 `app.py` 中的 VERSION 一致。工作流会打包、检查 EXE 启动和 ZIP 校验和，然后创建**草稿预发布版**，不会自动公开发布。

到 Releases 检查草稿标题、说明、Windows ZIP 和 SHA256SUMS.txt，确认无误后手动 Publish release。发布说明已准备在 `docs/releases/v0.2.0.md`。

也可以手动 Draft a new release，附上已准备的 Windows 压缩包，并注明是测试版。手动发布和标签工作流选择一种，避免为同一标签重复创建 Release。

公开后朋友从 Releases 下载 Windows ZIP；开发者从 Code 下载源码。`.exe` 及打包环境不需要加入 Git 仓库。

## 参考

- [GitHub CLI 草稿 Release 参数](https://cli.github.com/manual/gh_release_create)
- [工作流版本来源](docs/WORKFLOW_SOURCES.md)
