---
name: setup
description: 论文全文下载插件安装后的初始化，或打开 Elsevier 和 Wiley 的本机图形密钥配置窗口。
---
安装后运行设置、设置 Key 或更新 Key 时，直接通过本机 GUI 会话执行相对于本技能目录的 `python3 ../doi-pdf/scripts/open_settings.py`（Windows 可用 py -3）。工具调用用真实绝对脚本路径。窗口需访问桌面和系统密钥库；受沙箱限制时申请 GUI 运行权限。不要求用户运行终端命令。窗口由用户自行输入并保存，不读取屏幕、剪贴板或输入框，不索取密钥。启动成功仅表示窗口已打开，不代表已保存或通过出版商认证。若用户只询问配置状态，改用 configure.py status。
