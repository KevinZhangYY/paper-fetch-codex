# 论文全文下载 · Codex 插件

在 Codex 对话中发送：

> 请从 GitHub 仓库 KevinZhangYY/paper-fetch-codex 安装 paper-fetch@paper-tools 插件。

Codex 可以代为执行以下命令，用户无需手动打开终端：

    codex plugin marketplace add KevinZhangYY/paper-fetch-codex
    codex plugin add paper-fetch@paper-tools

随后打开新的 Codex 聊天。需要 Python 3.9+ 和 Poppler（pdfinfo、pdftotext 在 PATH 中）。macOS 可用 brew install poppler。Windows 如无 python3 命令，请用 py -3；保存目录应支持硬链接，如本机 NTFS。

## 填入自己的 Key

安装不会弹窗。直接发送 DOI；如果 Elsevier 或 Wiley 缺少对应凭据，窗口只显示该出版商的输入框。点击 **保存并继续下载** 后，插件继续下载同一篇文章。关闭窗口会取消本次下载。已配置对应 Key、下载 Springer Nature 文章或查询配置状态时均不会打开配置窗口。

需要换 Key 时，在聊天里说 **“更换论文下载的 Key”**。设置窗口可更新一项或两项，留空保留原值。请在本机窗口输入密钥，不要发到聊天中。保存只表示已写入系统密钥库，实际访问权限由出版商决定。

需要带 tkinter 的桌面 Python。macOS 使用登录钥匙串，Windows/Linux 需要当前 Python 的 keyring 和受支持的系统密钥库。已有环境变量优先。Springer Nature 不需要 Key。卸载不清除用户的系统凭据。

## 使用

- “下载 DOI <论文 DOI> 的完整 PDF。”
- “检查论文下载插件配置。”
- 配合 Zotero Desktop 和 Zotero 插件：“给 Zotero 的 指定分类补全文，跳过已有正文。” 

默认下载到当前工作目录，也可指定目录。通过 Crossref 获取 DOI 的出版商信息，再从对应出版商下载。文件须通过 PDF、题名或 DOI、页码及文末检查方可自动保存。单页短文、扫描件等可能需要人工核验。只在明确要求时写入 Zotero。插件不含任何用户的密钥、文献库或论文。卸载插件不会自动删除系统钥匙串内的凭据。

## 请求频率

同一系统用户的插件进程共享限速。Wiley 默认每分钟 5 次，Elsevier 12 次，Springer Nature 6 次，Crossref 20 次；请求均匀间隔，重定向也计入原服务。它们是插件的保守默认值，不代表账户配额。可用环境变量 PAPER_FETCH_WILEY_RPM、PAPER_FETCH_ELSEVIER_RPM、PAPER_FETCH_SPRINGER_RPM、PAPER_FETCH_CROSSREF_RPM 进一步调低为正整数。

收到 HTTP 429 即停止，不自动重试，至少冷却 10 分钟；更长的 Retry-After 或 Elsevier 配额重置时间优先。冷却跨重启保留。限速数据库只记录服务名称和时间，不记录 DOI 或 Key。其他设备、系统用户或独立下载工具的流量不在本插件的统计范围内。
