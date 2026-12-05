# Paper Fetch：在 Codex 中按 DOI 下载论文全文 PDF 和 XML

[English](../README.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md)

把 DOI 发给 Codex，即可用已有访问权限从 Elsevier、Wiley 或 Springer Nature 下载论文。配合 Zotero Desktop 和 Zotero 插件，还可以为指定分类补齐缺失的正文 PDF：已有正文的跳过，核验通过的附件挂回原条目。

要查题录，可说“用 Springer Metadata API 查询 DOI …”，或使用 `--format metadata`。插件使用独立的本机 Metadata Key 配置，返回 DOI 匹配的题录 JSON，不作为全文。

也可让插件按 DOI 为 Zotero 个人库中已有的期刊论文补齐空缺题录字段，保留已有值。

## 一句话安装

> 请从 GitHub 仓库 KevinZhangYY/paper-fetch-codex 安装 paper-fetch@paper-tools 插件。

安装后打开新的 Codex 对话。也可以使用命令行：

```sh
codex plugin marketplace add KevinZhangYY/paper-fetch-codex
codex plugin add paper-fetch@paper-tools
```

## 为 AI 阅读下载结构化 XML

对 Codex 说：“下载 DOI <论文 DOI> 的全文 XML。”只给 DOI 仍默认下载 PDF，也可以明确要求两种格式分别保存。XML 保留来源提供的章节、段落、参考文献和表格，便于按章节提取原文供 AI 阅读。

Elsevier 使用现有 Key 请求 Article Retrieval API 的全文 XML。Springer Nature 优先使用已配置的 Open Access Key 和有协议授权的 TDM Key，再查 Europe PMC。指定 `--format xml --springer-api oa` 或 `tdm` 时只用该官方接口，缺 Key 时弹窗。其他出版商（如 Wiley）通过 DOI 在 Europe PMC 查找开放的 JATS 全文，覆盖范围和版本因文章而异。插件核对 DOI 和结构化正文，不把元数据、摘要或从 PDF 转换的文本当作原始 XML。仅下载 XML 无需 Poppler；Europe PMC 默认每分钟最多请求 12 次。

## 用法示例

- **下载单篇：**“把 DOI <论文 DOI> 的完整 PDF 下载到我的下载目录。”
- **补齐分类：**“给 Zotero 的 <分类名> 补齐正文 PDF，跳过已有全文的条目，最后列出未下载的文章。”

插件通过 Crossref 识别出版商，再调用 Elsevier Article Retrieval API、Wiley TDM API 或 Springer Nature 官方 PDF 链接。能否获取全文取决于出版商授权、订阅或开放获取状态。保存前会检查 PDF 结构、首页 DOI 或题名、可用的题录页码范围及文末信息。单页短文和扫描件可能需要人工核验。

## Key 与运行环境

安装不弹窗。仅当下载缺少对应的 Elsevier 或 Wiley Key 时，才弹出本机窗口；点击 **保存并继续下载** 即可继续同一篇。Springer Nature PDF 无需配置 Key。要主动更换，可对 Codex 说“更换论文下载的 Key”。不要把 Key 发到聊天中。

需要带 Tkinter 的桌面 Python 3.9+、可在 PATH 中找到的 Poppler（`pdfinfo` 和 `pdftotext`），以及支持硬链接的保存目录。macOS 使用登录钥匙串；Windows 和 Linux 需要 Python 的 `keyring` 和受支持的系统密钥库。环境变量优先；卸载不会删除已保存的凭据。

## 批量下载与限速

默认每分钟请求数：Wiley 5、Elsevier 12、Springer Nature 6、Crossref 20。同一系统用户的多个进程共享限速。收到 HTTP 429 即暂停该服务至少 10 分钟；如接口要求更久，以更晚的重试或配额重置时间为准，重启后仍有效。可用 `PAPER_FETCH_<SERVICE>_RPM` 调低上限，例如 `PAPER_FETCH_WILEY_RPM=2`。其他用户、工具或设备产生的请求不在本机统计范围内。
