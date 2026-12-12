from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import csv
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).parent
RECEIPTS = ROOT / 'receipts'
HUBS = {
    'atlas': 'https://thevetatlas.com/vets/idaho/',
    'petgrid': 'https://petgrid.vet/vets/idaho',
}
VCA = [
    'https://vcahospitals.com/sitemap_index.xml',
    'https://vcahospitals.com/-/sitemap/sitemap-hospitals.xml',
    'https://vcahospitals.com/-/sitemap/sitemap-hospitals-idaho.xml',
]
SHELTER = ['https://www.animalshelter.org/veterinarian/Idaho/ID.html'] + [
    f'https://www.animalshelter.org/veterinarian/Idaho/ID/{n}.html' for n in range(2, 5)
]
SIGNAL = re.compile(
    r'(?i)chemotherap|electrochemotherap|radiation oncology|radiation therapy|cancer|oncolog|'
    r'tumou?r|(?:mass|lump|growth).{0,18}remov|splenectom|biops|mandibulect|'
    r'maxillect|dacvim|dacvs|board.certified|\b(?:ID|Idaho)\W+83\d{3}\b|\b208\W+\d{3}\W+\d{4}'
)
PATH = re.compile(r'(?i)/(?:[^/?]+/)*(?:cancer|oncolog|chemotherap|pet-surgery|surgery|surgical|soft-tissue|our-services|pet-services|services|advanced-care)(?:[^/?]*)/?$')
IRRELEVANT = re.compile(r'(?i)(?:instagram|facebook|tiktok|google|linkedin|banfield|petco|vip-petcare|vetiq|chamber|petgrid|thevetatlas)\.')
def fetch(url):
    result = {'url': url, 'checked_at': datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=9) as page:
            data = page.read()
            result.update(status=page.status, final_url=page.geturl(), sha256=sha256(data).hexdigest())
            return result, data.decode('utf-8','replace')
    except HTTPError as error:
        result.update(status=error.code, final_url=error.geturl())
    except Exception as error:
        result['error'] = str(error)
    return result, ''
def save(name, data):
    (RECEIPTS / name).write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')

def city(job):
    label, url = job
    receipt, body = fetch(url)
    rows = {}
    for src in re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', body,re.S):
        try:
            payload = json.loads(src)
        except json.JSONDecodeError:
            continue
        if not isinstance(payload,dict) or payload.get('@type') != 'ItemList':
            continue
        for item in payload.get('itemListElement', []):
            row = item.get('item', item)
            if row.get('name') and (row.get('@type')=='VeterinaryCare' or '/vet/idaho/' in (row.get('url') or '')):
                rows[(row.get('url'),row['name'])] = {k:row[k] for k in ('name','url','address','telephone') if k in row}
    if label=='atlas':
        for link, name in re.findall(r'<a\b[^>]+href="(/vet/idaho/[^"]+)"[^>]*>(.*?)</a>',body,re.S):
            address = urljoin(url,link)
            if address not in {row.get('url') for row in rows.values()}:
                title = unescape(re.sub(r'<[^>]+>','',name)).strip() or link.strip('/').rsplit('/',1)[-1]
                rows[(address,title)]={'name':title,'url':address}
    return {'directory':label,'request':receipt,'rows':list(rows.values())}

def page(url):
    receipt, body = fetch(url)
    if not body:
        return receipt
    html = re.sub(r'<(script|style|svg|noscript|header|footer)\b[^>]*>.*?</\1>', '\n',body,flags=re.S|re.I)
    html = re.sub(r'</(?:p|li|section|article|div|h[1-6]|td)>|<br\b[^>]*>', '\n',html,flags=re.I)
    lines = [re.sub(r'\s+',' ',x).strip() for x in unescape(re.sub(r'<[^>]*>',' ',html)).splitlines()]
    receipt['clinical_signals'] = list(dict.fromkeys(x for x in lines if 5<len(x)<1100 and SIGNAL.search(x)))[:50]
    final = receipt.get('final_url',url)
    netloc = urlparse(final).netloc.removeprefix('www.')
    links = {urljoin(final,unescape(link)).split('#')[0].split('?')[0].rstrip('/') for link in re.findall(r'href="([^"]+)"',body)}
    receipt['service_links'] = sorted(link for link in links if urlparse(link).netloc.removeprefix('www.')==netloc and PATH.search(urlparse(link).path))
    return receipt

def main():
    pool = ThreadPoolExecutor(14)
    requests, jobs = [], []
    for label, hub in HUBS.items():
        receipt, body = fetch(hub)
        requests.append(receipt)
        urls = sorted({urljoin(hub,href) for href in re.findall(r'href="(/vets/idaho/[a-z0-9-]+/?)"',body)})
        jobs.extend((label,url) for url in urls)
    cities=list(pool.map(city,jobs))
    save('directories.json',{'hubs':requests,'cities':cities})
    sitemap=[]
    for url in VCA:
        receipt, body = fetch(url)
        sitemap.append(receipt)
    branches={}
    if body:
        for node in ElementTree.fromstring(body).iter():
            if node.tag.endswith('}loc') and node.text:
                key=urlparse(node.text).path.strip('/').split('/')[0]
                branches.setdefault(key,[]).append(node.text)
    save('vca.json',{'requests':sitemap,'branch_urls':branches})
    shell=[]
    for receipt, body in pool.map(fetch,SHELTER):
        shell.append({'request':receipt,'id_zip_occurrences':len(re.findall(r'\bID(?:\s|&nbsp;)+83\d{3}',body))})
    save('animal-shelter.json',shell)
    links=set()
    for data in cities:
        if data['directory']=='petgrid':
            links.update(row.get('url') for row in data['rows'] if row.get('url'))
    links={url for url in links if url.startswith(('http://','https://')) and not IRRELEVANT.search(url)}
    primary=[]
    for row in csv.reader((ROOT/'clinic-rows.tsv').open(),delimiter='\t'):
        primary.extend([row[6],*[x for x in row[7].split('|') if x]])
    primary.extend(url for branch in branches.values() for url in branch if 'chemotherapy' in url or 'general-surgery' in url or 'oncology' in url)
    primary.extend((ROOT/'supporting-urls.txt').read_text().splitlines())
    shortlist=list(pool.map(page,dict.fromkeys(primary)))
    save('primary-branch-reads.json',shortlist)
    owned=list(pool.map(page,sorted(links)))
    save('directory-owned-homepages.json',owned)
    frontier={link for entry in owned for link in entry.get('service_links',[])}
    seen={row['url'].rstrip('/') for row in owned+shortlist}
    followups=list(pool.map(page,sorted(frontier-seen)))
    save('directory-discovered-services.json',followups)
    print(f'RECEIPTS_OK cities={len(cities)} primary={len(shortlist)} homepage={len(owned)} followup={len(followups)}')

if __name__ == '__main__':
    main()
