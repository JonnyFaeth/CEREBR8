"""Read-only public metadata connector; no scraping, private data or downloads."""
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = 'https://api.dandiarchive.org/api/dandisets/'

def fetch_public_metadata(limit=10):
    if not (1 <= limit <= 100): raise ValueError('limit must be 1..100')
    url = API+'?'+urlencode({'page_size':limit})
    request=Request(url,headers={'Accept':'application/json','User-Agent':'CEREBR8-research-catalog/0.1 (metadata-only)'})
    with urlopen(request,timeout=20) as r:
        payload=json.load(r)
    rows=payload.get('results',[])
    output=[]
    for row in rows[:limit]:
        did=row.get('identifier') or row.get('id')
        if not did: continue
        meta=row.get('most_recent_published_version') or {}
        md=meta.get('metadata') or {}
        output.append({'source':'DANDI','identifier':str(did),'name':md.get('name'),
                       'url':f'https://dandiarchive.org/dandiset/{did}',
                       'license_status':'review_required',
                       'version':meta.get('version'),'meta_only':True})
    return output

def sync_to(path,limit=10):
    output=fetch_public_metadata(limit)
    out=Path(path)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    return len(output)
