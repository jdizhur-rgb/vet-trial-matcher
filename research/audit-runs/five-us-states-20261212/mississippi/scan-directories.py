from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from lxml import html

HUBS = ('https://thevetatlas.com/vets/mississippi/', 'https://petgrid.vet/vets/mississippi')
HOSTS = frozenset(urlsplit(url).hostname for url in HUBS)
LOCALITY = re.compile(r'/vets/mississippi/[^/]+/?$')


class DirectoryRedirects(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        if urlsplit(newurl).hostname not in HOSTS:
            raise HTTPError(request.full_url, code, 'Redirect left directory host allowlist', headers, fp)
        return super().redirect_request(request, fp, code, message, headers, newurl)


def fetch(url):
    assert urlsplit(url).hostname in HOSTS
    receipt = {'url': url, 'utc_checked_at': datetime.now(timezone.utc).isoformat()}
    try:
        opener = build_opener(DirectoryRedirects)
        with opener.open(url, timeout=12) as response:
            body = response.read(2_500_000)
            receipt.update(status=response.status, final_url=response.url,
                           sha256=hashlib.sha256(body).hexdigest())
            return receipt, html.fromstring(body)
    except HTTPError as exc:
        receipt['status'] = exc.code
        return receipt, None
    except (URLError, OSError, ValueError) as exc:
        receipt['error'] = str(exc)
        return receipt, None


def candidates(url):
    receipt, page = fetch(url)
    if page is None:
        return receipt, []
    rows = []
    if urlsplit(url).hostname == 'thevetatlas.com':
        for link in page.xpath('//a[@href]'):
            path = urlsplit(link.attrib['href']).path
            name = ' '.join(link.text_content().split())
            if path.startswith('/vet/mississippi/') and name:
                rows.append((name, path))
    else:
        for anchor in page.xpath('//main//a[starts-with(@href,"tel:")]'):
            card = next((item for item in anchor.iterancestors() if item.xpath('.//h2|.//h3')), None)
            if card is not None:
                name = ' '.join(card.xpath('string((.//h2|.//h3)[1])').split())
                if name:
                    rows.append((name, anchor.get('href')))
    return receipt, sorted(set(rows))


def main():
    hub_receipts = []
    localities = set()
    for hub in HUBS:
        receipt, page = fetch(hub)
        hub_receipts.append(receipt)
        if page is None:
            continue
        for link in page.xpath('//a[@href]'):
            url = urljoin(receipt['final_url'], link.attrib['href'])
            parts = urlsplit(url)
            if parts.hostname in HOSTS and LOCALITY.fullmatch(parts.path) and not parts.query:
                localities.add(parts._replace(fragment='').geturl())
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(candidates, sorted(localities)))
    report = {'directory_hubs': hub_receipts, 'locality_pages_discovered': len(localities),
              'locality_pages_read': sum(visit.get('status') == 200 for visit, _ in results),
              'raw_candidate_rows': sum(len(rows) for _, rows in results),
              'directory_visits': [{'receipt': visit, 'leads': rows} for visit, rows in results]}
    path = Path('directory-receipts.json')
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(path)
    print({key: val for key, val in report.items() if isinstance(val, int)})


if __name__ == '__main__':
    main()
