"""Local-only publisher settings. No HTTP listener, telemetry, or secret output."""
import argparse
import os
import sys
import tkinter as tk
from tkinter import ttk
from configure import NAMES, save

class Settings:
    def __init__(self, root, writer=save, publisher=None):
        self.root, self.writer = root, writer
        self.publisher, self.saved = publisher, False
        root.title("论文全文下载 · Key 配置")
        root.resizable(True, False)
        box = ttk.Frame(root, padding=24)
        box.grid(sticky="nsew")
        root.columnconfigure(0, weight=1)
        box.columnconfigure(0, weight=1)
        ttk.Label(box, text="出版商访问密钥", font=("TkDefaultFont", 18, "bold")).grid(sticky="w")
        ttk.Label(box, text=("本次下载需要以下 Key。保存后将自动继续。" if publisher else "只填写要更新的 Key。留空会保留原有配置。")).grid(sticky="w", pady=(6, 14))
        self.fields = {}
        for i, (pub, name) in enumerate([(publisher, NAMES[publisher])] if publisher else NAMES.items()):
            label = ("Elsevier API Key" if pub=="elsevier" else "Wiley TDM Token")
            if os.environ.get(name):
                label += "（当前环境变量优先）"
            ttk.Label(box, text=label).grid(row=2+2*i, column=0, sticky="w")
            field = ttk.Entry(box, width=52, show="•", exportselection=False)
            field.grid(row=3+2*i, column=0, sticky="ew", pady=(4,12))
            self.fields[name] = field
        ttk.Label(box,text="密钥保存在本机系统密钥库。Springer Nature 无需填写。").grid(sticky="w")
        self.message = tk.StringVar()
        ttk.Label(box,textvariable=self.message,wraplength=450).grid(sticky="w",pady=(8,2))
        actions=ttk.Frame(box); actions.grid(sticky="e")
        ttk.Button(actions,text="关闭",command=root.destroy).pack(side="left",padx=6)
        ttk.Button(actions,text=("保存并继续下载" if publisher else "保存配置"),command=self.submit).pack(side="left")
        root.bind("<Return>",lambda _: self.submit())
        root.bind("<Escape>",lambda _: root.destroy())
        next(iter(self.fields.values())).focus_set()

    def submit(self):
        done=[]
        for name, field in self.fields.items():
            value=field.get().strip()
            if not value:continue
            label="Elsevier" if name==NAMES["elsevier"] else "Wiley"
            if any(ch.isspace() or not ch.isprintable() for ch in value):
                self.message.set(" ".join(done)+f" {label} 未保存：请检查是否包含空格或换行。");return
            try:self.writer(name,value)
            except Exception:
                self.message.set(" ".join(done)+f" {label} 未保存：请检查系统密钥库是否已解锁、当前 Python 是否支持其后端，然后重试。")
                return
            field.delete(0,tk.END);done.append(label+" 已保存。")
        if done and self.publisher:
            self.saved = True
            self.root.destroy()
            return
        self.message.set(" ".join(done) or "未填写新 Key，原配置没有改变。")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--publisher", choices=NAMES)
    publisher=parser.parse_args().publisher
    root=tk.Tk()
    window=Settings(root, publisher=publisher)
    root.lift()
    root.mainloop()
    sys.exit(2 if publisher and not window.saved else 0)
