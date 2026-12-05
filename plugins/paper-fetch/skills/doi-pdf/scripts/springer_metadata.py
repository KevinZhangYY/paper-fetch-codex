"""Query Springer Nature Meta for one exact DOI; never persist the request URL."""
import json
import os
import re
import tempfile
from pathlib import Path
from urllib import error, parse
from rate_limit import CoolingDown

def run_metadata(doi, dest, fetch, key):
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / (re.sub(r'[^a-zA-Z0-9._-]', '_', doi) + '.metadata.json')
    if target.exists():
        raise ValueError('Destination already exists: '+str(target))
    token = key('springer_meta')
    query = parse.urlencode({'q':'doi:'+doi, 'p':1, 'api_key':token})
    try:
        with fetch('https://api.springernature.com/meta/v2/json?'+query) as response:
            raw = response.read(4*1024*1024+1)
    except CoolingDown:
        raise
    except error.HTTPError as exc:
        raise ValueError(f'Springer Metadata API: HTTP {exc.code}') from None
    except (OSError, ValueError):
        raise ValueError('Springer Metadata API connection failed') from None
    if len(raw)>4*1024*1024:
        raise ValueError('Metadata response too large')
    records = json.loads(raw).get('records', [])
    record = next((r for r in records if isinstance(r,dict) and str(r.get('doi','')).strip().casefold()==doi.casefold() and r.get('title')), None)
    if not record:
        raise ValueError('No matching Springer metadata record with a title')
    data = json.dumps(record, ensure_ascii=False, indent=2)+'\n'
    if token in data or 'api_key=' in data.lower():
        raise ValueError('Unexpected credential in metadata response')
    with tempfile.TemporaryDirectory(dir=dest) as staging:
        tmp = Path(staging)/'record.json'
        tmp.write_text(data, encoding='utf-8')
        os.link(tmp, target)
    print('Springer Nature Metadata', target.resolve())
