"""Deduplicate directory and clinic leads without propagating network services."""
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import json,re,unicodedata

base=Path(__file__).resolve().parent
def normalize(s):
    s=unicodedata.normalize('NFKD',s.replace('ʻ','').replace('’','').replace("'",''))
    s=''.join(x for x in s if not unicodedata.combining(x)).lower()
    s=re.sub(r'\b(?:inc|llc|ltd)\b|[()]',' ',s)
    return re.sub(r'\W+',' ',s).strip()
def valid_url(url):
    url=url.strip()
    p=urlsplit(url)
    if p.scheme not in ('https','http') or '.' not in p.netloc or ' ' in p.netloc:
        return ''
    return urlunsplit(('https',p.netloc.lower(),p.path,'',''))
def city(s):
    key=normalize(s).replace(' town','').split(' hawaii')[0]
    return {'kamuela':'waimea','kauai':'','kailua kona':'kailua kona','kailua-kona':'kailua kona','molokai':'kaunakakai','lanai':'lanai city'}.get(key,key)
def phone(s):
    return re.sub(r'\D','',s)[-10:]
def site(url):
    return urlsplit(url).netloc.removeprefix('www.')

def lookup_cluster(group,e):
    if e['phone'] and e['phone'] in group['phones']:
        return True
    norm=normalize(e['name'])
    if norm not in group['name_keys']:
        return False
    target=city(e['city'])
    # Each identically named Vetco, Oahu and Kona branch needs its own phone/city.
    if target and group['cities'] and target not in group['cities']:
        return False
    if e['phone'] and group['phones']:
        return False
    return True

raw=json.loads((base/'directory-raw.json').read_text())['rows']
supp=json.loads((base/'roster-supplement.json').read_text())
patch=json.loads((base.parent/'proposed_changes.json').read_text())
existing=[*patch['add'],*(u['new'] for u in patch['update'])]
seed=[dict(name=e['name'],city=e['city'],street=e['street'],postal=e['postal_code'],phone=e['phone'],website=e['website'],
        directory='retained-care-review',locator=e['verification_url'],prior_id=e['source_id']) for e in existing]
manual=[
('Central Maui Animal Clinic','Kahului','808-893-2380','https://www.thrivepetcare.com/locations/hawaii/kahului/central-maui-animal-clinic'),
('West Maui Animal Clinic','Lahaina','808-662-0099','https://www.thrivepetcare.com/locations/hawaii/lahaina/west-maui-animal-clinic'),
('Kihei Veterinary Clinic','Kihei','808-879-5777','https://kiheiveterinaryclinic.com/'),
('Vetco Total Care Animal Hospital','Honolulu','808-373-3911',''),
('Vetco Total Care Animal Hospital','Kaneohe','808-466-6950',''),
('Newtown Veterinary Clinic','Aiea','808-488-3667',''),
('Pet Specialists of Hawaii','Waipahu','','https://www.pethospitalsofhawaii.com/'),
('Hawaii Veterinary Internal Medicine','Pearl City','',''),
('Maui Humane Society','Puunene','808-877-3680','https://www.mauihumanesociety.org/'),
('Waikoloa Veterinary Service','Waikoloa','808-657-0336','https://www.konavetservice.com/'),
('Hawaii Veterinary Vision Care','Honolulu','',''),
('Kauai Humane Society','Lihue','808-632-0610','https://kauaihumane.org/'),
('Kailua Animal Clinic','Kailua','808-263-8863','https://kailuaanimalclinic.com/'),
('The Pet Hospital Hilo','Hilo','808-961-0638','https://pethospitalhilo.com/')
]
added=[dict(name=n,city=c,phone=p,website=w,street='',postal='',directory='targeted-provider-follow-up',locator=w) for n,c,p,w in manual]
groups=[]
for entry in seed+raw+supp+added:
    e=dict(entry)
    e.update(phone=phone(e['phone']),website=valid_url(e['website']),name=e['name'].strip())
    if not e['name']:continue
    hits=[g for g in groups if lookup_cluster(g,e)]
    if len(hits)>1:
        best=[g for g in hits if e['phone'] and e['phone'] in g['phones']]
        hits=best or hits
    if hits:
        g=hits[0]
    else:
        g=dict(name=e['name'],raw=[],phones=[],name_keys=[],cities=[],websites=[],locators=[],prior_id=e.get('prior_id'))
        groups.append(g)
    g['raw'].append(e)
    for k,v in [('phones',e['phone']),('name_keys',normalize(e['name'])),('cities',city(e['city'])),('websites',e['website']),('locators',e['locator'])]:
        if v and v not in g[k]:g[k].append(v)
for i,g in enumerate(groups,1):g['lead_id']=f'HI-{i:03d}'
(base/'provider-union.json').write_text(json.dumps({'count':len(groups),'raw_rows':sum(len(g['raw']) for g in groups),'leads':groups},indent=2,ensure_ascii=False)+'\n')
print(len(groups),'lead groups',sum(len(g['raw']) for g in groups),'raw directory and prior rows',sum(len(g['websites'])>0 for g in groups),'have websites')
