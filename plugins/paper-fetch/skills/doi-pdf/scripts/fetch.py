"""Fetch a publisher PDF to a new file. Python standard library only."""
from verify_fulltext import assess
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from rate_limit import gate, deadline, CoolingDown
from urllib import request, parse, error

def normalize(raw):
    doi = re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)', '', raw.strip(), flags=re.I)
    doi = parse.unquote(doi)
    if not re.fullmatch(r'10\.\d{4,9}/[^\s?#]+', doi, re.I):
        raise ValueError('Invalid DOI')
    return doi

def fetch(url, headers=None):
    if parse.urlsplit(url).scheme != 'https':
        raise ValueError('HTTPS required')
    req = request.Request(url, headers={'User-Agent':'doi-pdf/1.0'})
    for k,v in (headers or {}).items():
        req.add_unredirected_header(k,v)
    class Redirect(request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, hdrs, newurl):
            if parse.urlsplit(req.full_url).hostname == 'api.springernature.com':
                raise ValueError('Springer API redirect refused')
            if parse.urlsplit(newurl).scheme != 'https':
                raise ValueError('Insecure redirect')
            return super().redirect_request(req,fp,code,msg,hdrs,newurl)
    host = parse.urlsplit(url).hostname
    service = {'api.elsevier.com':'elsevier', 'api.wiley.com':'wiley',
               'www.ebi.ac.uk':'europepmc', 'api.crossref.org':'crossref'}.get(host, 'springer')
    class PacedHTTPS(request.HTTPSHandler):
        def https_open(self, outgoing):
            gate(service)
            response = super().https_open(outgoing)
            try:
                until = deadline(service, response.status, response.headers, time.time())
                if until:
                    gate(service, until=until)
                if response.status == 429:
                    raise CoolingDown(f'{service} HTTP 429：冷却已记录，本次下载停止。')
                return response
            except BaseException:
                response.close()
                raise
    return request.build_opener(request.ProxyHandler({}),Redirect(),PacedHTTPS()).open(req,timeout=45)

class MissingCredential(ValueError):
    pass

def secret(name):
    if os.getenv(name):
        return os.environ[name]
    if sys.platform == 'darwin':
        p = subprocess.run(['/usr/bin/security','find-generic-password','-s','doi-pdf:'+name,'-a','doi-pdf','-w'],capture_output=True,text=True)
        if p.returncode == 0 and p.stdout.strip():
            return p.stdout.strip()
        if p.returncode not in (0, 44):  # errSecItemNotFound maps to 44
            raise ValueError('无法读取系统钥匙串，请解锁或允许访问后重试。')
    if sys.platform != 'darwin':
        try:
            import keyring
            if type(keyring.get_keyring()).__module__ in ('keyring.backends.SecretService','keyring.backends.Windows','keyring.backends.libsecret'):
                v=keyring.get_password('doi-pdf:'+name,'doi-pdf')
                if v:return v
        except ImportError:pass
    raise MissingCredential('Missing credential: '+name)

def download_key(publisher):
    from configure import NAMES
    name = NAMES[publisher]
    try:
        return secret(name)
    except MissingCredential:
        pass
    gui = Path(__file__).with_name('settings_gui.py')
    result = subprocess.run([sys.executable, '-B', str(gui), '--publisher', publisher])
    if result.returncode == 2:
        raise ValueError('已取消配置，本次下载已停止。')
    if result.returncode:
        raise ValueError('无法打开本机密钥窗口，请检查桌面会话和 tkinter。')
    return secret(name)

def route(doi):
    enc=parse.quote(doi,safe='')
    with fetch('https://api.crossref.org/works/'+enc) as r:
        meta=json.load(r)['message']
    links=meta.get('link',[])
    hosts={parse.urlsplit(l['URL']).hostname for l in links}
    pub=meta.get('publisher','').lower()
    if 'elsevier' in pub or 'api.elsevier.com' in hosts:
        return meta, [('Elsevier','https://api.elsevier.com/content/article/doi/'+parse.quote(doi,safe='/'),{'Accept':'application/pdf','X-ELS-APIKey':download_key('elsevier')})]
    if 'wiley' in pub or 'api.wiley.com' in hosts:
        return meta, [('Wiley','https://api.wiley.com/onlinelibrary/tdm/v1/articles/'+enc,{'Wiley-TDM-Client-Token':download_key('wiley')})]
    official={'link.springer.com','www.nature.com','nature.com','rdcu.be','link.springernature.com'}
    if 'springer' in pub or 'nature publishing' in pub or hosts & official:
        urls=[l['URL'] for l in links if l.get('content-type')=='application/pdf' and parse.urlsplit(l['URL']).hostname in official]
        for url in [meta.get('resource',{}).get('primary',{}).get('URL','')]:
            p=parse.urlsplit(url)
            if p.hostname in {'www.nature.com','nature.com'} and p.path.startswith('/articles/'):
                urls.append('https://'+p.hostname+p.path+'.pdf')
        urls.append('https://link.springer.com/content/pdf/'+parse.quote(doi,safe='/')+'.pdf')
        return meta, [('Springer Nature',re.sub('^http:', 'https:',u),{}) for u in dict.fromkeys(urls)]
    raise ValueError('Unsupported publisher: '+pub)

def run(raw,dest):
    doi=normalize(raw)
    dest.mkdir(parents=True,exist_ok=True)
    target=dest/(re.sub(r'[^a-zA-Z0-9._-]','_',doi)+'.pdf')
    if target.exists(): raise ValueError('Destination already exists: '+str(target))
    failures=[]
    meta, candidates = route(doi)
    for label,url,headers in candidates:
        try:
            with tempfile.TemporaryDirectory(dir=dest) as staging:
                tmp=Path(staging)/"download.pdf"
                with fetch(url,headers) as r, tmp.open("w+b") as f:
                    first=r.read(8)
                    if not first.startswith(b'%PDF-'): raise ValueError('Non-PDF response ('+r.headers.get_content_type()+')')
                    f.write(first)
                    while chunk:=r.read(128*1024): f.write(chunk)
                    f.flush()
                    f.seek(max(0,f.tell()-2048))
                    if b'%%EOF' not in f.read(): raise ValueError('Incomplete PDF')
                try:
                    ok, detail = assess(tmp,doi,(meta.get("title") or [""])[0],meta.get("page",""))
                except (OSError,subprocess.SubprocessError,AttributeError) as e:
                    raise ValueError("无法核验正文，请安装 Poppler 或人工核验") from e
                if not ok: raise ValueError(detail)
                os.link(tmp,target)
                print(label,target.resolve(),target.stat().st_size,'bytes')
                return
        except error.HTTPError as e:
            failures.append('HTTP '+str(e.code))
            if e.code not in (404,406): break
        except CoolingDown:
            raise
        except ValueError as e:
            failures.append(str(e))
    raise ValueError('; '.join(failures))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('doi')
    ap.add_argument('--out',type=Path,default=Path.cwd())
    ap.add_argument('--format',choices=['pdf','xml','metadata'],default='pdf')
    ap.add_argument('--springer-api',choices=['auto','oa','tdm'],default='auto')
    a=ap.parse_args()
    if a.springer_api != 'auto' and a.format != 'xml': ap.error('--springer-api requires --format xml')
    try:
        if a.format == "metadata":
            from springer_metadata import run_metadata
            run_metadata(normalize(a.doi), a.out, fetch, download_key)
        elif a.format == "xml":
            from fulltext_xml import run_xml
            def optional(pub):
                from configure import NAMES
                try: return secret(NAMES[pub])
                except MissingCredential: return None
            run_xml(normalize(a.doi), a.out, fetch, download_key, optional, a.springer_api)
        else:
            run(a.doi,a.out)
    except (OSError,ValueError,KeyError) as e: sys.exit(str(e))
