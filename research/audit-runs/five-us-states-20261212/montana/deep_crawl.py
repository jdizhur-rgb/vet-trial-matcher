"""Build a deduplicated Montana discovery roster and native evidence frontier."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlparse, urlunparse

from collect_evidence import HERE, anchors, capture, normalized, write


SHELTER = 'https://animalshelter.org/veterinarian/Montana/MT.html'
BRINGFIDO = 'https://www.bringfido.com/resource/veterinarians/state/montana/'
SEARCH = re.compile(
    r'chemotherap|oncolog|cancer treat|[mM]ass(?:es)?(?:.{0,10}) remov|'
    r'tumou?r .{0,7}remov|(?:remov|resect|excis).{0,35}\b(?:mass|tumou?r)|'
    r'palladia|oncept|electrochemotherap|radioiodine|radiation (?:therap|oncolog)|'
    r'anticancer|mastectomy|splenectomy', re.I,
)
MEDICAL_PATH = re.compile(r'surgery|surgic|oncolog|chemoth|radioiodine|(?:canine-|pet-)?cancer|tumor|procedure', re.I)
GENERAL_PATH = re.compile(r'services|treatment|specialt|who-we-are|doctors|veterinarians|our-team|staff|about', re.I)
NON_SOURCE = re.compile(r'facebook|instagram|linkedin|youtube|google|bing|yellowpages|petvetlocator|'
                        r'bringfido|animalshelter|vetstoria|petdesk|pawlicy|thryv|scratchpay|yelp|bbb\.|tiktok', re.I)


def clean_url(url):
    p = urlparse(url)
    if p.scheme not in ('http', 'https') or not p.hostname:
        return None
    return urlunparse(p._replace(fragment='', query='' if p.hostname != 'animalshelter.org' else p.query))


def details(url):
    receipt, root = capture(url)
    if root is None:
        return receipt
    for s in root.xpath('//script[@type="application/ld+json"]/text()'):
        try:
            item = json.loads(s)
        except (TypeError, ValueError):
            continue
        if isinstance(item, dict) and item.get('address'):
            addr = item['address']
            if isinstance(addr, dict):
                receipt.update(name=item.get('name'), city=addr.get('addressLocality'), street=addr.get('streetAddress'),
                               zip=addr.get('postalCode'), phone=item.get('telephone'))
    receipt.setdefault('name', normalized(' '.join(root.xpath('//h1//text()'))))
    # Action buttons from nearby recommendations sit under .lc-actions. They describe other clinics.
    source_links = []
    for a in root.xpath('//a[normalize-space(.)="Visit website" or normalize-space(.)="Official website"]/@href'):
        target = clean_url(urljoin(url, a))
        if target and not NON_SOURCE.search(urlparse(target).netloc):
            source_links.append(target)
    receipt['primary_website_links'] = sorted(set(source_links))
    receipt['secondary_service_signals'] = [
        normalized(x.text_content()) for x in root.xpath('//main//li|//main//p')
        if not x.xpath('ancestor::*[contains(@class,"lc card")]')
        and SEARCH.search(normalized(x.text_content())) and len(normalized(x.text_content())) < 400
    ][:10]
    return receipt


def shelter():
    receipts, records, queue, seen = [], [], [SHELTER], set()
    while queue:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        receipt, root = capture(url)
        receipts.append(receipt)
        if root is None:
            continue
        for div in root.xpath('//div[@class="veterinarian"]'):
            links = [item for item in anchors(div, url) if '_rId' in item[0]]
            if links:
                detail, name = links[0]
                strings = [normalized(t) for t in div.stripped_strings] if hasattr(div, 'stripped_strings') else [
                    normalized(t) for t in div.xpath('.//text()') if normalized(t)
                ]
                value = ' '.join(strings)
                match = re.search(r'(?P<city>[A-Za-z][A-Za-z .-]+),\s*MT\s*(?P<zip>59[0-9]{3})', value)
                phone = re.search(r'(?:\(?406\)?[ .-]*)[0-9]{3}[ .-]*[0-9]{4}', value)
                city_line = normalized(' '.join(div.xpath('.//span[@class="city"]//text()')))
                records.append({
                    'name': name, 'city': city_line, 'zip': match.group('zip') if match else None,
                    'phone': phone.group(0) if phone else None, 'address_text': value,
                    'detail_url': detail, 'directory_url': url,
                })
        queue.extend(href.split('#')[0] for href, title in anchors(root, url) if href not in seen and
                     ('/veterinarian/Montana/' in href or '/veterinarian/' in href and 'State=MT' in href)
                     and re.search(r'\b(next|previous|prev|\d+)\b', title, re.I))
    write('deep-shelter-directory.json', {'requests': receipts, 'records': records})


def bringfido():
    receipts, records, url, seen = [], [], BRINGFIDO, set()
    while url and url not in seen:
        seen.add(url)
        receipt, root = capture(url)
        receipts.append(receipt)
        if root is None:
            break
        for h in root.xpath('//h2[@class="propertyTile__name"]'):
            links = h.xpath('./a[starts-with(@href,"/resource/")]')
            if not links:
                continue
            link = links[0]
            location = h.getparent().xpath('.//a[@class="propertyTile__location"]//text()')
            city = normalized(' '.join(location)).removesuffix(', MT')
            records.append({
                'name': normalized(link.text_content()), 'city': city,
                'detail_url': urljoin(url, link.get('href')), 'directory_url': url,
            })
        url = next((href for href, title in anchors(root, url) if BRINGFIDO in href and title == 'See More Results'), None)
    write('deep-bringfido-directory.json', {'requests': receipts, 'records': records})


def listings():
    rosters = json.loads((HERE / 'secondary-city-rosters.json').read_text())['municipalities']
    by_link = defaultdict(list)
    for entry in rosters:
        for link in entry['directory_links']:
            by_link[link].append(entry['requested_url'])
    results = []
    with ThreadPoolExecutor(12) as pool:
        for link, result in zip(sorted(by_link), pool.map(details, sorted(by_link))):
            result['discovery_routes'] = by_link[link]
            results.append(result)
            if len(results) % 40 == 0:
                write('deep-locator-listings.json', results)
    write('deep-locator-listings.json', results)


def native_page(url):
    receipt, root = capture(url)
    if root is None:
        return receipt
    receipt['title'] = normalized(' '.join(root.xpath('//title/text()')))
    receipt['heading'] = normalized(' '.join(root.xpath('//h1//text()')))
    host = urlparse(receipt.get('final_url', url)).netloc.removeprefix('www.')
    local_routes = {}
    for href, label in anchors(root, receipt.get('final_url', url)):
        canonical = clean_url(href)
        if not canonical or urlparse(canonical).netloc.removeprefix('www.') != host or canonical == url:
            continue
        match = urlparse(canonical).path + ' ' + label
        if MEDICAL_PATH.search(match) or GENERAL_PATH.search(match):
            if not re.search(r'/category/|/tag/|/feed/|/wp-|\\.pdf$', canonical, re.I):
                local_routes[canonical] = label
    receipt['clinical_routes'] = local_routes
    sections = root.xpath('//main//h1|//main//h2|//main//li|//main//p') or root.xpath('//h1|//h2|//li|//p')
    receipt['clinical_signals'] = list(dict.fromkeys(
        x for el in sections if SEARCH.search(x := normalized(el.text_content())) and len(x) <= 700
    ))[:25]
    strings = root.xpath('//a[starts-with(@href,"tel:")]/@href')
    receipt['tel'] = sorted({s.removeprefix('tel:') for s in strings})
    return receipt


def scan():
    listings = json.loads((HERE / 'deep-locator-listings.json').read_text())
    evidence = json.loads((HERE / 'primary-native-receipts.json').read_text())
    follow = json.loads((HERE / 'remaining.json').read_text())
    seed_urls = {
        url.replace('http:', 'https:', 1) for record in listings for url in record.get('primary_website_links', [])
    }
    seed_urls.update(row['requested_url'] for row in evidence)
    seed_urls.update(url for record in follow for url in record['urls']
                     if not NON_SOURCE.search(urlparse(url).netloc) and not url.endswith('.pdf'))
    checkpoint = []
    with ThreadPoolExecutor(12) as pool:
        for record in pool.map(native_page, sorted(seed_urls)):
            checkpoint.append(record)
            if len(checkpoint) % 35 == 0:
                write('deep-official-seeds.json', checkpoint)
    write('deep-official-seeds.json', checkpoint)
    seen = {row['requested_url'] for row in checkpoint}
    links = {
        route for row in checkpoint for route in row.get('clinical_routes', {})
        if route not in seen
    }
    additional = []
    with ThreadPoolExecutor(12) as pool:
        for record in pool.map(native_page, sorted(links, key=lambda u: (not bool(MEDICAL_PATH.search(u)), u))):
            additional.append(record)
            if len(additional) % 40 == 0:
                write('deep-official-child-reads.json', additional)
    write('deep-official-child-reads.json', additional)


if __name__ == '__main__':
    import sys

    {'shelter': shelter, 'bringfido': bringfido, 'listings': listings, 'scan': scan}[sys.argv[1]]()
