"""Capture receipts from publicly linked Montana sources."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

from lxml import html

HERE = Path(__file__).resolve().parent
INDEX = 'https://petvetlocator.com/montana/'
SOURCE_FLAGS = re.compile(
    r'chemotherap|oncolog|cancer|tumou?r.{0,25}(?:remov|surg)|mass(?:es)?.{0,30}(?:remov|surg)'
    r'|(?:remov|excisi)[^.;,]{0,45}(?:mass(?:es)?|tumou?r)|\b406[-.) ]|\bMT[ ,]+59[0-9]{3}',
    re.I,
)


def write(name, value):
    dest = HERE / name
    tmp = dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    tmp.replace(dest)


def capture(url):
    receipt = {'requested_url': url, 'attempted_at': datetime.now(timezone.utc).isoformat()}
    try:
        req = Request(url, headers={'User-Agent': 'Vet Cancer Care Finder evidence review'})
        with urlopen(req, timeout=12) as response:
            body = response.read(4_000_000)
            receipt.update(status=response.status, final_url=response.url, sha256=sha256(body).hexdigest())
            if 'html' not in response.headers.get('Content-Type', ''):
                return receipt, None
    except HTTPError as error:
        receipt.update(status=error.code, final_url=error.url, error=str(error))
        return receipt, None
    except (OSError, ValueError) as error:
        receipt.update(error=str(error))
        return receipt, None
    try:
        return receipt, html.fromstring(body)
    except (ValueError, html.ParserError) as error:
        receipt['error'] = str(error)
        return receipt, None


def normalized(value):
    return ' '.join(value.split())


def anchors(root, base):
    if root is None:
        return []
    return [
        (urljoin(base, tag.get('href')), normalized(tag.text_content()))
        for tag in root.xpath('//a[@href]') if normalized(tag.text_content())
    ]


def review(url):
    receipt, root = capture(url)
    if root is None:
        return receipt
    receipt['title'] = normalized(' '.join(root.xpath('//title/text()')))
    facts = (normalized(node.text_content()) for node in root.xpath('//h1|//h2|//li|//p|//address|//td'))
    receipt['signals'] = list(dict.fromkeys(fact for fact in facts if len(fact) < 650 and SOURCE_FLAGS.search(fact)))[:26]
    receipt['phone_links'] = sorted(set(root.xpath('//a[starts-with(@href,"tel:")]/@href')))
    return receipt


def city(url):
    receipt, root = capture(url)
    receipt['directory_links'] = {
        href: label for href, label in anchors(root, url) if urlparse(href).path.startswith('/listing/')
    }
    return receipt


def directory():
    receipt, root = capture(INDEX)
    urls = sorted({
        href for href, label in anchors(root, INDEX)
        if re.fullmatch('/montana/[^/]+/', urlparse(href).path)
    })
    with ThreadPoolExecutor(12) as pool:
        records = list(pool.map(city, urls))
    write('secondary-city-rosters.json', {'index': receipt, 'municipalities': records})


def primary():
    rows = [line.split('|') for line in (HERE / 'accepted-evidence.psv').read_text().splitlines()]
    urls = {url for row in rows for url in [row[7], *row[8].split()]}
    urls.update({
        'https://www.bridgervetspecialists.com/services/oncology.html',
        'https://www.bridgervetspecialists.com/staff',
        'https://www.bridgervetspecialists.com/services/dental.html',
        'https://www.missionvalleyvetclinicmt.com/services.pml',
        'https://www.missionvalleyvetclinicmt.com/our-team.pml',
        'https://www.missionvalleyvetclinicmt.com/small-animal-services.pml',
        'https://vcahospitals.com/find-a-hospital/location-directory',
        'https://vcahospitals.com/amherst/services/advanced-care/oncology',
        'https://vcahospitals.com/amherst/services/primary-care/general-surgery',
    })
    with ThreadPoolExecutor(12) as pool:
        results = list(pool.map(review, sorted(urls)))
    write('primary-native-receipts.json', results)


if __name__ == '__main__':
    import sys

    {'directory': directory, 'primary': primary}[sys.argv[1]]()
