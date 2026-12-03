# 工作流依赖

GitHub Actions 固定到以下官方版本的完整提交 SHA，后续可由 Dependabot 提议更新。

- [actions/checkout v7.0.1](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1)
- [actions/setup-python v7.1.0](https://github.com/actions/setup-python/commit/6d4fd22b20465ccc0f7354476588e8df7c9ca0e0)
- [actions/upload-artifact v7.0.2](https://github.com/actions/upload-artifact/commit/cf430e030ddbb5b0abf93d22962f4752f3646cd9)
- [GitHub CLI 创建 Release 参数](https://cli.github.com/manual/gh_release_create)

工作流只在手动运行或推送版本标签时打包。标签发布步骤创建草稿预发布版，不自动公开发布。
普通 PR 只执行检查，不触发打包与发布。本地检查不代替远程工作流结果，请在发布前到 Actions 确认实际运行结果。
