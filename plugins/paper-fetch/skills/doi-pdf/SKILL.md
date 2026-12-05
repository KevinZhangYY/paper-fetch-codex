---
name: doi-pdf
description: 给出单独的 DOI 或 DOI 链接时，默认下载论文原文 PDF；请求全文 XML、JATS 或用于 AI 的结构化正文时下载 XML，也可按 DOI 查询 Springer Nature Metadata API 题录；处理论文下载插件配置和凭据状态检查；也用于给指定 Zotero 条目或集合补全文 PDF。若用户已指定翻译、引用或分析等其他目的，以该目的为准。
---

用户需要设置或更新 Key 时，使用本插件 setup 技能打开本机图形窗口；不能读取用户输入或让用户将密钥发到聊天中。仅查询状态时使用 configure.py status。环境变量优先于系统密钥库。独立下载不依赖 Zotero。安装时不运行设置。下载脚本自行识别出版商，缺 Key 时等待对应窗口保存，随后继续当前 DOI；不要另开设置窗口或重复启动下载。关闭窗口即取消，批量任务本轮跳过同一出版商剩余缺 Key 项。已有 Key 但收到 401/403 时，不自动要求更换。批量下载按顺序运行，避免重复弹窗。

Springer Nature 题录：明确请求 Metadata API 或 Springer 题录时，运行同一条下载命令加 `--format metadata`，以独立 Metadata Key 请求官方 JSON；缺 Key 时仅弹对应窗口。题录不算全文。仅在明确要求补齐 Zotero 题录时，读取个人库原条目快照，按 DOI 获取官方题录，用 Zotero 桌面异步 JavaScript 执行 scripts/fill-metadata.js 中的 fillSpringerMetadata(key, version, 本机题录文件路径, apply)。version 取自同一次预览的桌面条目对象；本地 HTTP API 返回的版本可能不同，应先核对 HTTP 快照与桌面对象的 DOI 和待补字段。默认预览，明确授权后 apply=true。只填映射中有可靠值的空字段，不合并作者、标签、笔记或附件。回读原 key，与写前快照对照全部字段，仅允许预期新增和系统版本/修改时间变化。

XML：运行同一条下载命令并加 `--format xml`。PDF 和 XML 都需要时分别运行，分别报告结果。仅 XML 不依赖 Poppler；Elsevier 请求带 Key 的 FULL XML，Springer 优先使用已配置的 OA 和有协议授权的 TDM Key，未配置或无匹配时再查 Europe PMC。用户指定 Springer 官方 OA/TDM 时加 `--springer-api oa` 或 `tdm`，缺对应 Key 时按需弹窗，绝不切换来源；只指定官方来源时先尝试 OA。其他出版商按 DOI 查 Europe PMC 开放全文。说明实际来源，不将开放库版本称为出版社定稿。不以元数据、摘要或 PDF 转换结果代替原始 XML。用户限制来源时遵守限制，Zotero 补 PDF 不将 XML 计为已有 PDF。

从本技能目录运行 `python3 scripts/fetch.py 'DOI' --out '目标目录'`。默认保存到当前工作目录，回报实际文件链接。脚本按 Crossref 的文章记录识别出版商，使用本机直连网络；使用机构订阅时在校园网或学校授权的网络环境中运行。网络被沙箱限制时申请该次网络访问。

Elsevier Article Retrieval API：请求 PDF，使用 ELSEVIER_API_KEY。Wiley TDM API：编码完整 DOI，使用 WILEY_TDM_TOKEN。脚本先读取环境变量，其次读取 macOS 登录钥匙串（服务 doi-pdf:变量名，账户 doi-pdf）。不要把密钥写进技能、下载地址或结果。Springer Nature：优先使用 Crossref 登记的出版商 PDF 链接，其次使用 Nature 或 SpringerLink 的正式 PDF 入口，按开放获取或机构权限获取；这是出版商网页下载方式，不把元数据 API 当作订阅全文接口。

401/403 记录为当前方式未获授权，不推断学校一定未订阅。若 Springer 返回网页、要求机构登录或验证，用浏览器打开 DOI 的正式页面，使用官方 Download PDF 按钮。用户明确限定只走 API 时不得改用网页而不说明。所有自动请求均走 fetch.py 的跨进程限速器；不要并行改用 curl 或浏览器绕过冷却。429 或本地冷却提示停止该服务批次，遵循 Retry-After；不要循环重试。不要把 HTML、摘要、XML 或补充材料作为原文 PDF。文件已存在时核对 DOI、文件头及完整性再复用，不覆盖。

## Zotero 补全

仅当用户指定 Zotero 目标时写入。加载已安装的 zotero:Zotero 技能：先运行其 helper 的 status --json，再 search / children（批量按指定集合分页）。匹配规范化 DOI 和父条目 key，区分个人库和群组库。检查子附件是否已有可读取的正文 PDF；只有补充材料时仍需补正文。多条同 DOI 且目标不明时列出候选，不猜。默认不创建重复题录，不扫描未指定的库。

将缺失的 PDF 下载到本地暂存目录。使用 Zotero Desktop 的“添加附件 → 附加文件的已存储副本”（也可把本地文件拖到已核对的父条目上）。插件的 RIS 导入不会给既有条目挂附件，本地只读 API 也不能写入。附件写入后用 children 和 file-url 核对子条目的父 key、类型和本地文件，成功后再清理临时副本。桌面写入不可用时保留文件并给出路径，标记“已下载，未挂接”。不要直接编辑 zotero.sqlite 或 storage。批量任务分别报告已补、已存在、未授权和需人工处理。

## 批处理与正文核验

下载脚本依赖 Poppler 的 pdfinfo、pdftotext。在保存最终文件前检查首页 DOI 或题名、题录页码范围及末页结束标记或参考文献。即便 HTTP 200，出版商也可能只回传第一页；不得挂接此类预览。一页短文、扫描件、作者稿、附录结尾等自动检查不通过时，结合出版社标注和页面内容人工核实，避免机械拒绝。批量操作先按集合 key 分页建清单，每个父条目单独留存已存在、成功、失败状态；已存在的正文不覆盖。无正文时可复用同 DOI 的已验证本地副本。额外的 OpenAlex、Crossref 批量补查须在用户授权的服务和字段范围内进行，不发送库名、键、标签或笔记。优先用已登记的出版商或开放获取链接；记录版本，保留逐篇失败原因，限流时暂停。

当本地 API 403 且 Connector 200 时，正常退出 Zotero，再用 Zotero 插件 helper 的 enable 写入偏好，重开后以实际 API 200 为准。在 Zotero 运行时改 prefs 可能被退出流程覆盖。批量挂接可使用 Zotero 桌面官方 JavaScript API Zotero.Attachments.importFromFile：导入前逐项复核文库、分类、父 key、DOI 和子附件是否发生变化，指定 parentItemID。导入后从本地 API 回读 children、file/view/url，将 Zotero 存储副本与已验证的下载件比对 SHA-256；只有比对成功才记为已挂接。中断后先回读，避免重复导入。

批量桌面导入函数见 scripts/attach-manifest.js，由 Zotero「工具 → 开发者 → 运行 JavaScript」异步调用 attachVerified(清单绝对路径, 个人库分类键)。本地 JSON 数组每项包含 key、doi、file、sha（已核验源文件的 SHA-256）、before（导入前该条目现有附件键数组）。先排除已有可读正文，再建立清单；函数会拒绝源文件、条目或附件集合已变化的记录。群组库不要使用此个人库函数。
