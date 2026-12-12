from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from urllib.error import HTTPError
import json
import re

from lxml import html

base=Path(__file__).resolve().parent

def clean(s):
    return ' '.join(s.split())

def strip_phone(s):
    return re.sub(r'\D','',s or '')[-10:]

def fetch(url):
    record=dict(url=url,checked_at=datetime.now(timezone.utc).isoformat())
    try:
        with urlopen(url,timeout=11) as response:
            body=response.read(2_600_000)
            record.update(status=response.status, final_url=response.url, sha256=sha256(body).hexdigest())
            return record,html.fromstring(body)
    except HTTPError as err:
        record.update(status=err.code,error=str(err))
    except Exception as err:
        record['error']=str(err)
    return record,None

def structured(doc):
    for s in doc.xpath('//script[@type="application/ld+json"]'):
        try:
            loaded=json.loads(s.text)
        except (TypeError,ValueError):
            continue
        yield from loaded if isinstance(loaded,list) else (loaded,)

def row(data, directory, url):
    address=data.get('address',{})
    site=data.get('url','')
    if not isinstance(address,dict):
        address={}
    return dict(name=data.get('name',''),directory=directory,locator=url,
                city=address.get('addressLocality',''),street=address.get('streetAddress',''),postal=address.get('postalCode',''),phone=strip_phone(data.get('telephone')),
                website=site if site and urlsplit(site).netloc!=urlsplit(url).netloc else '')

def parse_atlas(pair):
    url, label=pair
    receipt,doc=fetch(url)
    data=next((d for d in structured(doc) if d.get('@type')=='VeterinaryCare'),None) if doc is not None else None
    city=urlsplit(url).path.strip('/').split('/')[2].replace('-',' ')
    return receipt,[row(data or dict(name=label,address={'addressLocality':city}),'vet-atlas',url)]

def parse_petgrid(url):
    receipt,doc=fetch(url)
    if doc is None:
        return receipt,[]
    items=[e['item'] for d in structured(doc) if d.get('@type')=='ItemList' for e in d.get('itemListElement',[]) if e.get('item',{}).get('@type')=='VeterinaryCare']
    return receipt,[row(item,'petgrid',url) for item in items]

index=json.loads((base.parent/'directory-readback.json').read_text())
atlas=sorted({(url,name) for i in index for url,name in i['provider_links'] if url.startswith('https://thevetatlas.com/vet/hawaii/')})
petgrid=sorted({i['url'] for i in index if 'petgrid.vet/' in i['url']})
with ThreadPoolExecutor(max_workers=8) as pool:
    raw=list(pool.map(parse_petgrid,petgrid))
    raw.extend(pool.map(parse_atlas,atlas))
piles=[r for _,block in raw for r in block]
(base/'directory-raw.json').write_text(json.dumps({'source_attempts':[r for r,_ in raw],'rows':piles},indent=2,ensure_ascii=False)+'\n')
print('Roster',len(atlas),len(petgrid),len(piles),'rows from',len(raw),'source requests',sum(c.get('status')==200 for c,_ in raw),'HTTP 200')
