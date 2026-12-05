"""Private, interactive publisher credential setup; never accepts keys as arguments."""
import argparse, re, subprocess, getpass, os, shutil, sys
from pathlib import Path
NAMES = {'elsevier':'ELSEVIER_API_KEY', 'wiley':'WILEY_TDM_TOKEN', 'springer_oa':'SPRINGER_OA_API_KEY', 'springer_tdm':'SPRINGER_TDM_API_KEY', 'springer_meta':'SPRINGER_METADATA_API_KEY'}
LABELS = dict(zip(NAMES.values(), ['Elsevier API Key','Wiley TDM Token','Springer Nature Open Access API Key','Springer Nature TDM Key / Metric','Springer Nature Metadata API Key']))

def save(name, value):
    service='doi-pdf:'+name
    if sys.platform != 'darwin':
        try: import keyring
        except ImportError: raise ValueError('请安装 python keyring 与系统密钥库，或在启动 Codex 前配置 '+name)
        mod=type(keyring.get_keyring()).__module__
        if mod not in ('keyring.backends.SecretService','keyring.backends.Windows','keyring.backends.libsecret'):
            raise ValueError('没有可确认的系统密钥库；请改用环境变量 '+name)
        keyring.set_password(service,'doi-pdf',value);return
    # Use the same Keychain client as the downloader. Credentials go to stdin, never argv.
    if not re.fullmatch(r'[A-Za-z0-9_./-]+',value) or not re.fullmatch(r'[A-Z0-9_]+',name):
        raise ValueError('无效的出版商 Key 格式')
    command=f'add-generic-password -U -a doi-pdf -s {service} -w {value}\n'
    proc=subprocess.run(['/usr/bin/security','-i'],input=command,text=True,capture_output=True,timeout=60)
    check=subprocess.run(['/usr/bin/security','find-generic-password','-s',service,'-a','doi-pdf','-w'],
                         capture_output=True,text=True,timeout=30)
    if proc.returncode or check.returncode or check.stdout.strip()!=value:
        raise ValueError('系统钥匙串未保存')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('publisher',choices=['status',*NAMES]);a=ap.parse_args()
    if a.publisher=='status':
        from fetch import secret
        for label,n in NAMES.items():
            try:present=bool(secret(n))
            except (ValueError,OSError):present=False
            print(label,'已配置' if present else '未配置')
        for tool in ('pdfinfo','pdftotext'): print(tool,'可用' if shutil.which(tool) else '未安装')
        return
    if not sys.stdin.isatty():raise ValueError('请在自己的交互式终端输入 Key，请勿通过聊天、参数或管道传入。')
    v=getpass.getpass(f'{a.publisher} Key（输入隐藏，直接回车取消）: ').strip()
    if v:save(NAMES[a.publisher],v);print('已保存到当前用户的系统密钥库。')
if __name__=='__main__':
    try:main()
    except (ValueError,OSError) as e:sys.exit(str(e))
