"""Launch a local window from Codex without keeping a terminal session open."""
import subprocess, sys
from pathlib import Path
import time
if __name__=="__main__":
    opts=({'creationflags':subprocess.CREATE_NO_WINDOW} if sys.platform=='win32' else {'start_new_session':True})
    exe=Path(sys.executable)
    if sys.platform=='win32' and exe.with_name('pythonw.exe').exists():exe=exe.with_name('pythonw.exe')
    p=subprocess.Popen([str(exe),'-B',str(Path(__file__).with_name('settings_gui.py'))],
                       stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**opts)
    time.sleep(1)
    if p.poll() not in (None,0):sys.exit('配置窗口启动失败：需要本地图形会话及支持 tkinter 的 Python。')
    print('已启动本地密钥配置窗口。')
