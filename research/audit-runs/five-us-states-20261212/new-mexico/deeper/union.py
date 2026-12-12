import collections
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).parent
source_rows=json.loads((ROOT/'raw-roster.json').read_text())


def norm(v):
    v=unicodedata.normalize('NFKD',v.casefold())
    v=''.join(c for c in v if not unicodedata.combining(c))
    return ' '.join(re.findall(r'[a-z0-9]+',v))


def identity(v):
    basic=norm(v)
    swap={
        "vca veterinary care animal hospital and referral center primary":"vca veterinary care animal hospital and referral center",
        "vca veterinary care animal hospital and referral center specialty":"vca veterinary care animal hospital and referral center",
        "moreno valley veterinary services":"angel fire small animal hospital",
        "raton veterinary clinic":"raton veterinary hospital",
        "hobbs animal clinic pc":"hobbs animal clinic pet care",
        "hobbs animal clinic and pet care":"hobbs animal clinic pet care",
        "san juan vet hospital":"san juan veterinary hospital",
    }
    if basic in swap: return swap[basic]
    return re.sub(r'\b(and |pc|llc)\b','',basic).strip()


def phone(v):
    n=re.sub(r'[^0-9]','',v)
    return n[-10:] if len(n) in (10,11) else ''


def street(v):
    v=v.split('·')[0].split(',')[0].strip()
    v=norm(v)
    v=re.sub(r'\b(\d{5})(?: \d{4})?$', '', v)
    swaps={"street":"st","road":"rd","avenue":"ave","suite":"ste","parkway":"pkwy","highway":"hwy","boulevard":"blvd","drive":"dr","south":"s","north":"n","east":"e","west":"w"}
    return ' '.join(swaps.get(x,x) for x in v.split())


def key_matches(a,b):
    a_name,b_name=identity(a['name']),identity(b['name'])
    a_phone,b_phone=phone(a['phone']),phone(b['phone'])
    a_addr,b_addr=street(a['street_hint']),street(b['street_hint'])
    if a['profile'] and b['profile'] and a['profile']==b['profile']: return True
    if a_name==b_name and a_phone and a_phone==b_phone: return True
    if a['city_key']!=b['city_key']: return False
    if a_phone and a_phone==b_phone:
        left,right=set(a_name.split()),set(b_name.split())
        tokens=left&right
        named_chain=bool(tokens-{'veterinary','clinic','hospital','animal','center','dr','dvm','pet'})
        if (a_addr and a_addr==b_addr) or named_chain: return True
    if a_name!=b_name:
        return False
    if a_phone and b_phone and a_phone!=b_phone: return False
    if a_addr and b_addr and a_addr!=b_addr:
        house_a,house_b=re.search(r'^\d+',a_addr),re.search(r'^\d+',b_addr)
        if house_a and house_b and house_a.group()!=house_b.group(): return False
    return True


groups=[]
for r in sorted(source_rows,key=lambda x:(x['directory']=='atlas', not bool(x['website_hint']),x['name'])):
    found=[i for i,g in enumerate(groups) if any(key_matches(r,v) for v in g)]
    if not found:
        groups.append([r])
    elif len(found)==1:
        groups[found[0]].append(r)
    else:
        r['ambiguous_duplicate_hints'] = sorted({g['name'] for i in found for g in groups[i]})
        groups.append([r])

noncore=re.compile(r'equine|dairy|wildlife|aquatic|zoo|animal control|(?:cat|dog) grooming|trainer|^vetco vaccination clinic$|^banfield foundation$|pet cremation|^humane society|spay neuter transport|vaccine clinic|animal acupuncture|outreach|animal chiropractor|^progressive dairy',re.I)
rows=[]
for group in groups:
    anchor=group[0]
    named_city=collections.Counter(x['city_key'] for x in group).most_common(1)[0][0]
    unique=[(x['directory'],x['name'],x['city_key'],x['street_hint'],x['phone'],x['website_hint'],x['profile']) for x in group]
    leader=anchor['name']
    packed={
        "candidate_id": hashlib.sha256((identity(leader)+'|'+named_city+'|'+phone(anchor['phone'])+'|'+street(anchor['street_hint'])).encode()).hexdigest()[:16],
        "name":leader,"city_key":named_city,
        "names":sorted(set(x['name'] for x in group)),
        "phones":sorted(set(phone(x['phone']) for x in group if phone(x['phone']))),
        "addresses":sorted(set(x['street_hint'] for x in group if x['street_hint'])),
        "site_hints": sorted(set(x['website_hint'] for x in group if x['website_hint'])),
        "roster_rows": [dict(zip(["directory","name","city_key","street_hint","phone","website_hint","profile"],z)) for z in unique],
    }
    if noncore.search(leader): packed['screening_hint']='apparent noncore scope; check for companion services when evidence suggests them'
    rows.append(packed)
assert sum(len(x['roster_rows']) for x in rows)==len(source_rows)
assert len({r['candidate_id'] for r in rows})==len(rows)
(ROOT/'clinic-union.json').write_text(json.dumps(sorted(rows,key=lambda x:(x['city_key'],x['name'])),indent=2,ensure_ascii=False)+'\n')
print(f"{len(source_rows)} local directory rows, {len(rows)} merged candidate identities, {sum(bool(x.get('screening_hint')) for x in rows)} presumptive noncore identities")
