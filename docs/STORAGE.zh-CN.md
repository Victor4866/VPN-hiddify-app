# IOS8 VPN Windows 安装包本地归档

- 更新：2026-12-03（北京时间，UTC+08:00）
- 基线：`main` / `bf46ed66e92c13b3c7cfa54659d6f4e4041e052a`
- 范围：在自己的 Windows 设备上归档**现成**的安装资产；不是构建、签名、发布、安装或 VPN 配置操作。

项目盘管理器可读 [目录声明](../.ios8/storage-layout.json)。`IOS8_STORAGE_ROOT` 是 SSD 挂载根；这些目录在 `<盘根>/VPN-hiddify-app/` 下并列：

| 目录 | 用途 |
| --- | --- |
| `源码/` | GitHub 检出；只有这里参加源码同步。 |
| `出餐口/windows/{preview,candidate,release}/<UTC 批次>/` | 操作者明确选择的 Windows 资产；保留原文件，避免覆盖。 |
| `数据/日志/windows-archive.jsonl` | 本地归档日志，仅记 UTC 时间、类型、SHA-256、字节数；不记录令牌、来源路径、配置或内容。 |
| `备份/` | 操作者管理的脱敏交接／恢复材料，不自动导出设备凭据、密钥或客户端配置。 |

## 把已下载的 Windows 资产放进出餐口

原流程不变：[Windows 正式候选](IOS8-WINDOWS-RELEASE.zh-CN.md)和[预览工作流](../.github/workflows/windows-installer-preview.yml)产出各自固定名称，构建中间目录和 GitHub Actions 的 `out/` 不改。先确定工件来自正确工作流、版本与提交；正式包仍必须按原流程验来源、签名与哈希。**未签名预览不能算正式包，候选也不等于 Release。**

在 Windows PowerShell 中执行（需要 Python 3.8+；不需要安装 Python 包）：

```powershell
$env:IOS8_STORAGE_ROOT = 'S:/'
$expected = Read-Host '从已核实的资产清单粘贴安装 EXE 的 SHA-256'
python scripts/archive-ios8-windows.py --asset "$HOME\Downloads\IOS8-VPN-Windows-x64-Signed-Candidate.exe" --sha256 $expected
```

先用管理器建立盘根下 `VPN-hiddify-app` 项目目录。脚本只接受工作流约定的单个资产文件；类别由文件名决定。它不访问网络、不解包、不执行文件，也不验证证书。哈希必须来自可信的**资产级**来源，不要用 Actions 外层 ZIP 的哈希代替 EXE 哈希。哈希不符即拒收，也不会把文件写入正式目录。浏览器下载位置不变。已归档但日志未写时，回执 `logSaved: false`；不重复归档，先检查权限。运行态配置和系统凭据不搬动。没有适合归档的资产时，不运行此命令。

## 更新与验收

2026-12-03：建立三类本地目录约定，加了一个可选的有哈希校验的 Windows 资产归档入口。未修改 Flutter、CI、签名、原构建目录、服务端或现役安装。隔离测试使用纯测试字节；不宣称 Windows 实机安装或正式发行通过。

独立回归：`python tests/test_ios8_windows_archive.py`。测试目录由 Python 临时创建，不接触已有项目盘或真实资产。
