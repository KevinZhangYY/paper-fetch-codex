"""Retrieve original structured XML, verifying article identity and body before saving."""
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from urllib import parse, error
from rate_limit import CoolingDown
import xml.etree.ElementTree as ET

EPMC = 'https://www.ebi.ac.uk/europepmc/webservices/rest'
LIMIT = 32 * 1024 * 1024

def local(node):
    return node.tag.rsplit('}', 1)[-1]

def validate(data, doi):
    if len(data) > LIMIT:
        raise ValueError('XML exceeds 32 MiB')
    try:
        article = ET.fromstring(data)
    except ET.ParseError as exc:
        raise ValueError('Invalid or truncated XML') from exc
    if local(article) == 'article':
        ids = [n for n in article.findall('./{*}front/{*}article-meta/{*}article-id')
               if n.get('pub-id-type') == 'doi']
        body = article.find('./{*}body')
    elif local(article) == 'full-text-retrieval-response':
        ids = article.findall('./{*}coredata/{*}doi')
        body = article.find('./{*}originalText//{*}body')
    else:
        raise ValueError('Expected JATS or Elsevier full-text XML')
    if not any((n.text or '').strip().casefold() == doi.casefold() for n in ids):
        raise ValueError('Article DOI mismatch')
    if body is None or not any(local(p) in ('p','para','simple-para') and ''.join(p.itertext()).strip()
                               for p in body.iter()):
        raise ValueError('No structured article body; metadata or abstract only')

def springer_article(doi, mode, token, fetch):
    path = {'oa':'openaccess/jats','tdm':'xmldata/jats'}[mode]
    query = parse.urlencode({'q':'doi:'+doi, 'p':1, 'api_key':token})
    try:
        with fetch('https://api.springernature.com/'+path+'?'+query) as response:
            data = response.read(LIMIT+1)
    except error.HTTPError as exc:
        raise ValueError(f'Springer {mode}: HTTP {exc.code}') from None
    except CoolingDown:
        raise
    except (OSError, ValueError):
        raise ValueError('Springer API connection failed') from None
    if len(data) > LIMIT: raise ValueError('XML exceeds 32 MiB')
    try: root = ET.fromstring(data)
    except ET.ParseError: raise ValueError('Invalid Springer XML') from None
    if local(root) == 'article':
        validate(data, doi)
        return data
    for article in root.findall('./{*}records/{*}article'):
        candidate = ET.tostring(article, encoding='utf-8', xml_declaration=True)
        try: validate(candidate, doi)
        except ValueError: continue
        return candidate
    raise ValueError('No matching JATS article with a structured body')

def run_xml(doi, dest, fetch, key, optional=lambda pub: None, springer_api="auto"):
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / (re.sub(r'[^a-zA-Z0-9._-]', '_', doi) + '.xml')
    if target.exists():
        raise ValueError('Destination already exists: '+str(target))
    with fetch('https://api.crossref.org/works/'+parse.quote(doi, safe='')) as r:
        meta = json.load(r)['message']
    publisher = meta.get('publisher','').lower()
    hosts = {parse.urlsplit(link.get('URL','')).hostname for link in meta.get('link',[])}
    springer = ('springer' in publisher or 'nature publishing' in publisher or
                bool(hosts & {'www.nature.com','nature.com','link.springer.com','link.springernature.com'}))
    if springer_api != 'auto' and not springer:
        raise ValueError('DOI not identified as Springer Nature')
    data = None
    if springer:
        for mode in (('oa','tdm') if springer_api == 'auto' else (springer_api,)):
            pub = 'springer_'+mode
            token = optional(pub) if springer_api == 'auto' else key(pub)
            if not token: continue
            try:
                data = springer_article(doi, mode, token, fetch)
                source = 'Springer Nature '+mode.upper()
                break
            except CoolingDown: raise
            except ValueError as exc:
                if springer_api != 'auto': raise
                print(exc, file=sys.stderr)
    headers = {}
    if data is not None:
        pass
    elif 'elsevier' in meta.get('publisher','').lower() or any(parse.urlsplit(link.get('URL','')).hostname == 'api.elsevier.com' for link in meta.get('link',[])):
        url = 'https://api.elsevier.com/content/article/doi/'+parse.quote(doi,safe='/')+'?view=FULL'
        headers = {'Accept':'text/xml','X-ELS-APIKey':key('elsevier')}
        source = 'Elsevier'
    else:
        query = parse.urlencode({'query':'DOI:"'+doi.replace('"','')+'" AND OPEN_ACCESS:Y','format':'json'})
        with fetch(EPMC+'/search?'+query) as r:
            rows = json.load(r).get('resultList',{}).get('result',[])
        pmc = next((row['pmcid'] for row in rows if row.get('doi','').casefold()==doi.casefold()
                    and re.fullmatch('PMC[0-9]+',row.get('pmcid') or '')), None)
        if not pmc:
            raise ValueError('No matching open full-text XML found in Europe PMC')
        source = 'Europe PMC '+pmc
        url = EPMC+'/'+pmc+'/fullTextXML'
    if data is None:
        with fetch(url, headers) as r:
            data = r.read(LIMIT+1)
    validate(data, doi)
    with tempfile.TemporaryDirectory(dir=dest) as staging:
        tmp = Path(staging)/'download.xml'
        tmp.write_bytes(data)
        os.link(tmp, target)
    print(source, target.resolve(), len(data), 'bytes')
