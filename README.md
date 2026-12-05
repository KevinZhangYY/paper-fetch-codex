# 论文全文下载 · Codex 插件

在 Codex 对话中发送：

> 请从 GitHub 仓库 KevinZhangYY/paper-fetch-codex 安装 paper-fetch@paper-tools 插件，安装后打开 Key 配置窗口。

Codex 可以代为执行以下命令，用户无需手动打开终端：

    codex plugin marketplace add KevinZhangYY/paper-fetch-codex
    codex plugin add paper-fetch@paper-tools

随后打开新的 Codex 聊天。需要 Python 3.9+ 和 Poppler（pdfinfo、pdftotext 在 PATH 中）。macOS 可用 brew install poppler。Windows 如无 python3 命令，请用 py -3；保存目录应支持硬链接，如本机 NTFS。

## 填入自己的 Key

安装后在 Codex 插件页选择 **设置 / Set up**，或在聊天里说 **“打开论文下载的 Key 配置窗口”**。在本机窗口填写 Elsevier API Key、Wiley TDM Token，点击 **保存配置**。可以只填一项，留空不会删除已有密钥；保存表示本机写入成功，实际访问权限在下载时验证。不需要在终端输入 Key，也不要把 Key 发给聊天。

需要带 tkinter 的桌面 Python。macOS 使用登录钥匙串，Windows/Linux 需要当前 Python 的 keyring 和受支持的系统密钥库。已有环境变量优先。Springer Nature 不需要 Key。卸载不清除用户的系统凭据。

## 使用

- “下载 DOI <论文 DOI> 的完整 PDF。”
- “检查论文下载插件配置。”
- 配合 Zotero Desktop 和 Zotero 插件：“给 Zotero 的 指定分类补全文，跳过已有正文。” 

默认下载到当前工作目录，也可指定目录。通过 Crossref 获取 DOI 的出版商信息，再从对应出版商下载。文件须通过 PDF、题名或 DOI、页码及文末检查方可自动保存。单页短文、扫描件等可能需要人工核验。只在明确要求时写入 Zotero。插件不含任何用户的密钥、文献库或论文。卸载插件不会自动删除系统钥匙串内的凭据。
