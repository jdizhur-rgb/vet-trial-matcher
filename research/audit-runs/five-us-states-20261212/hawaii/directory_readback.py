"""Record the live public locality directories that informed HI discovery."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from urllib.error import HTTPError
import json

from lxml import html

base = Path(__file__).resolve().parent
roots = ['https://thevetatlas.com/vets/hawaii/', 'https://petgrid.vet/vets/hawaii/']

def fetch(url):
    report = {'url': url, 'checked_at': datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url, timeout=14) as response:
            content = response.read(3_000_000)
            document = html.fromstring(content)
            links = [(urljoin(response.url, a.attrib['href']), ' '.join(a.text_content().split()))
                     for a in document.xpath('//a[@href]')]
            report.update(status=response.status, final_url=response.url, sha256=sha256(content).hexdigest(),
                          links=links)
    except HTTPError as error:
        report.update(status=error.code, error=str(error))
    except Exception as error:
        report['error'] = str(error)
    return report

with ThreadPoolExecutor(max_workers=12) as pool:
    indexes = list(pool.map(fetch,roots))
    locality = {url for report in indexes for url,_ in report.get('links',[])
                if '/vets/hawaii/' in urlsplit(url).path and len(urlsplit(url).path.strip('/').split('/'))==3}
    reports = list(pool.map(fetch,sorted(locality)))
    for report in reports:
        report['provider_links'] = [(url,label) for url,label in report.pop('links',[])
                                    if '/vet/hawaii/' in urlsplit(url).path or label.startswith('Website ')]
    (base/'directory-readback.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
    print(f'HI directory readback: {len(reports)} locality pages, {sum(r.get("status")==200 for r in reports)} HTTP 200')
