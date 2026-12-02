# IOS8 VPN 客户端中文交接

- 最后更新时间：**2026-12-02 22:24（北京时间，UTC+08:00）**
- 核对基线：`main` · `4046fd1b372177a94430d403f65ad0ed5366185d`
- 改动范围：维护文档和注释；本次未部署，不更改运行逻辑。

这是公开的 Hiddify 客户端派生仓库。这里只记录公开源码结构与构建核对项，不记录私人账号、连接资料或部署环境。

| 位置 | 用途 |
| --- | --- |
| [README_cn.md](../README_cn.md) | 中文项目范围、目标平台和许可 |
| [lib/core/localization/locale_preferences.dart](../lib/core/localization/locale_preferences.dart) | 读取本地语言偏好、首次使用默认值及旧值兼容 |
| [Windows 正式候选说明](IOS8-WINDOWS-RELEASE.zh-CN.md) | 区分未签名预览、正式候选与实机验证 |
| [iPhone 状态说明](ios8-iphone-status.zh-CN.md) | 记录源码及安装交付前仍需验证的项目 |
| [AGENTS.md](../AGENTS.md) | 维护改动、测试和上游贡献的约定 |

文档和注释改动不代表 Flutter 构建、安装或平台签名验收；发布结论以具体构建、候选签名和实机回执为准。不要改生成代码或提交签名材料。
