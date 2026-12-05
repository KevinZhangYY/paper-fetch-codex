"""Retrieve original structured XML, verifying article identity and body before saving."""
import json
import os
import re
import tempfile
from pathlib import Path
from urllib import parse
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

def run_xml(doi, dest, fetch, key):
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / (re.sub(r'[^a-zA-Z0-9._-]', '_', doi) + '.xml')
    if target.exists():
        raise ValueError('Destination already exists: '+str(target))
    with fetch('https://api.crossref.org/works/'+parse.quote(doi, safe='')) as r:
        meta = json.load(r)['message']
    headers = {}
    if 'elsevier' in meta.get('publisher','').lower() or any(parse.urlsplit(link.get('URL','')).hostname == 'api.elsevier.com' for link in meta.get('link',[])):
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
    with fetch(url, headers) as r:
        data = r.read(LIMIT+1)
    validate(data, doi)
    with tempfile.TemporaryDirectory(dir=dest) as staging:
        tmp = Path(staging)/'download.xml'
        tmp.write_bytes(data)
        os.link(tmp, target)
    print(source, target.resolve(), len(data), 'bytes')
