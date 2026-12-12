"""Trace clinical service links under each named clinic's public site."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin,urlsplit,urlunsplit
from urllib.request import urlopen
from urllib.error import HTTPError
import json, re

from lxml import html

base=Path(__file__).resolve().parent
leads=json.loads((base/'provider-union.json').read_text())['leads']
skipids={'HI-030','HI-046','HI-065','HI-071','HI-079','HI-110','HI-111','HI-113','HI-114','HI-115','HI-119','HI-120','HI-121','HI-130'}
nofollow={'linktr.ee','instagram.com','facebook.com','us.vetstoria.com','pay.withcherry.com','www.veterinarians.cc'}
hold={
 'https://ainahainapethospital.com','https://alohaanimal.com/','https://armsofaloha.com',
 'https://bigislandpetcarecenter.org/pet-surgery-keeau-hawaiian-paradise-park/',
 'https://lanaiveterinarycare.com/','https://leeanimalhospital.com/surgery-cases/',
 'https://veterinaryassociateshawaii.com/','https://www.mauivetclinic.com/','https://www.acfanimals.org',
 'https://www.ainahouanimalhospital.com/','https://www.featherandfur.com/','https://www.gwpetclinic.com/',
 'https://www.hawaiikaivetclinic.com/','https://www.islandveterinarycenter.com/','https://www.kailuaanimalclinic.com',
 'https://www.kapoleipethospital.net/','https://www.kauaiveterinary.com/','https://www.kauaiveterinary.com/services/',
 'https://www.kiheiveterinaryclinic.com','https://www.kingstreetpethospital.com/','https://www.kokuapetclinichawaii.net',
 'https://www.mauilaniveterinaryhospital.com/','https://www.mtcpetclinic.com/','https://www.oahuvc.com/',
 'https://www.petclinichonolulu.com/','https://www.pilina.vet/','https://www.surfpaws.net/',
 'https://www.tradewindspets.com/','https://www.verchawaii.com/','https://www.verchawaii.com/services/oncology',
 'https://www.vetinkihei.com/','https://www.waianaevet.com','https://www.yourvetmaui.com',
}
holdkeys={u.rstrip('/') for u in hold}
nav=re.compile(r'chemoth|oncolog|cancer|tumor|mass.remov|surg|(?:^|[/-])(?:service|services|care)(?:$|[/-])|specialt|refer|procedure|treatmen|about|team|veterinarian',re.I)
exclude=re.compile(r'lost-|insurance|boarding|coupon|career|wellness.plan|blog|tag/|press|article|news|archive|woff|pdf|jpg|png|employ|shop|product|sitemap|category|privacy|feed|signup',re.I)
key=re.compile(r'electrochem|chemo\w+|radiation therapy|radiation oncolog|\boncology\b|oncologic|cryosurg|targeted therap|immunotherap|tumou?r|(?:mass(?:es)?|lumps?|lesions?) (?:and/or )?(?:remov\w+|excis\w+|biops\w+)|(?:remov\w+|excis\w+|biops\w+) (?:\w+ ){0,2}(?:mass(?:es)?|growths?|lumps?)',re.I)

def clean(url):
    p=urlsplit(url)
    return urlunsplit((p.scheme,p.netloc.lower(),p.path,p.query if p.query.startswith('page=') else '', ''))

def host(url):
    return urlsplit(url).netloc.lower().removeprefix('www.')

def native(url):
    r={'url':url,'checked_at':datetime.now(timezone.utc).isoformat()}
    if url.rstrip('/') in holdkeys:
        return dict(r,status=None,attempted=False,reason='prior exact native access limitation retained'),[]
    try:
        with urlopen(url,timeout=9) as response:
            body=response.read(2_400_000)
            final=response.url
            r.update(status=response.status,final_url=final,sha256=sha256(body).hexdigest(),attempted=True)
        doc=html.fromstring(body)
        if r['status']!=200: return r,[]
        titles=doc.xpath('//title/text()')
        r['title']=' '.join(titles[0].split()) if titles else ''
        page_links=[]
        for a in doc.xpath('//a[@href]'):
            u=clean(urljoin(final,a.attrib['href']))
            if host(u)!=host(final) or urlsplit(u).scheme not in ('https','http') or u==clean(final):continue
            label=' '.join(a.text_content().split())
            path=urlsplit(u).path
            if nav.search(path) and not exclude.search(path):
                page_links.append((u,label))
        for el in doc.xpath('//script|//style|//header|//footer|//nav|//noscript'):
            el.getparent().remove(el)
        texts=[' '.join(t.split()) for t in doc.xpath('//text()') if t.strip()]
        r['signals']=list(dict.fromkeys(t[:280] for t in texts if key.search(t) and len(t)>3))[:35]
        r['clinical_text_present']=len(' '.join(texts))>=900
        return r,list(dict.fromkeys(page_links))
    except HTTPError as err:
        return dict(r,status=err.code,attempted=True,error=str(err)),[]
    except Exception as err:
        return dict(r,status=None,attempted=True,error=str(err)),[]

def score(u):
    p=urlsplit(u).path
    if re.search(r'oncol|chemoth|cancer|tumor|radiation|ect-|mass|surg',p,re.I):return 0
    if re.search(r'service|specialt|refer|treat|procedure',p,re.I):return 1
    return 2

def scan(lead):
    branch=lead['lead_id']
    prior=lead.get('prior_id')
    if branch in skipids or prior:
        return dict(lead_id=branch,roots=[],review='prior clinical evidence' if prior else 'nonclinical directory lead')
    candidates=sorted(set(lead['websites']),key=lambda w:(host(w) in nofollow, not w.endswith('/'), len(w)))
    candidates=[u for u in candidates if host(u) not in nofollow]
    roots=[]
    links=[]
    for u in candidates:
        if any(host(r['url'])==host(u) for r in roots):continue
        receipt,follow=native(u)
        roots.append(receipt)
        links.extend(follow)
        if sum(x.get('status')==200 for x in roots)>=1:break
    requests=[*roots]
    seen={r['url'].rstrip('/') for r in roots}
    owned=set()
    for _ in range(3):
        next_urls=sorted({u for u,_ in links if u.rstrip('/') not in seen},key=lambda u:(score(u),len(u)))[:13]
        if not next_urls:break
        new_links=[]
        for u in next_urls:
            if u.rstrip('/') in seen:continue
            seen.add(u.rstrip('/'))
            receipt, follow=native(u)
            requests.append(receipt)
            new_links.extend(follow)
        links=new_links
    return dict(lead_id=branch,roots=[r['url'] for r in roots],requests=requests)
 
with ThreadPoolExecutor(max_workers=18) as pool:
    result=list(pool.map(scan,leads))
(base/'native-service-survey.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
rows=[req for v in result for req in v.get('requests',[])]
print('Provider groups',len(result),'requests',len(rows),'200s',sum(x['status']==200 for x in rows),'hits',sum(bool(x.get('signals')) for x in rows))
