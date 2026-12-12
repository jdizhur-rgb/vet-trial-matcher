from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit

from runpy import run_path

fetch = run_path(str(Path(__file__).with_name("scan-directories.py")))["fetch"]

DIR = Path.cwd()
ROOTS = {'thevetatlas.com', 'petgrid.vet'}
SOURCE = DIR / 'directory-receipts.json'
DETAIL = DIR / 'named-directory-details.json'


def read(file):
    return json.loads(file.read_text())


def save(file, data):
    temporary = file.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(file)


def phone(raw):
    number = re.sub(r'\D', '', raw or '')
    return number[-10:] if len(number) in {10, 11} else ''


def norm(text):
    text = re.sub(r'&', ' and ', text.lower())
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', text).split())


def slug(text):
    return norm(text).replace(' ', '-')


def visible(node):
    return ' '.join(node.text_content().split())


def atlas(request):
    url, city, name = request
    receipt, page = fetch(url)
    info = {'name': name, 'city': city, 'source': url}
    if page is None:
        return receipt, [info]
    for script in page.xpath('//script[@type="application/ld+json"]'):
        try:
            schema = json.loads(script.text or '{}')
        except ValueError:
            continue
        if not isinstance(schema, dict) or schema.get('@type') != 'VeterinaryCare':
            continue
        addr = schema.get('address', {})
        info.update(phone=phone(schema.get('telephone')), city=addr.get('addressLocality') or city,
                    street=addr.get('streetAddress'), postal=addr.get('postalCode'),
                    region=addr.get('addressRegion'))
        break
    return receipt, [info]


def petgrid(url):
    receipt, page = fetch(url)
    if page is None:
        return receipt, []
    rows = {}
    city = urlsplit(url).path.rstrip('/').split('/')[-1]
    for a in page.xpath('//main//a[starts-with(@href,"tel:")]'):
        card = next((item for item in a.iterancestors() if item.xpath('.//h2|.//h3')), None)
        if card is None:
            continue
        name = ' '.join(card.xpath('string((.//h2|.//h3)[1])').split())
        telephone = phone(a.get('href'))
        if not name or not telephone:
            continue
        websites = [urljoin(url, link.get('href')) for link in card.xpath('.//a[@href]')
                    if visible(link).lower().startswith('website')]
        rows[(name, telephone)] = {'name': name, 'phone': telephone, 'city': city,
                                   'source': url, 'candidate_site': websites[0] if websites else None}
    return receipt, list(rows.values())


def capture():
    raw = read(SOURCE)['directory_visits']
    details, petgrid_urls = {}, set()
    for x in raw:
        source = x['receipt']['url']
        p = urlsplit(source)
        assert p.hostname in ROOTS
        if p.hostname == 'petgrid.vet':
            petgrid_urls.add(source)
            continue
        for name, path in x['leads']:
            if not path.startswith('/vet/mississippi/'):
                continue
            source_url = urljoin(source, path)
            city = urlsplit(source_url).path.split('/')[3]
            details[source_url] = (source_url, city, name)
    with ThreadPoolExecutor(max_workers=14) as executor:
        atlas_results = list(executor.map(atlas, sorted(details.values())))
        petgrid_results = list(executor.map(petgrid, sorted(petgrid_urls)))
    save(DETAIL, [{'receipt': receipt, 'rows': rows} for receipt, rows in atlas_results + petgrid_results])


def identity_roster(records):
    rows = [item for request in records for item in request['rows']]
    state = defaultdict(list)
    for candidate in rows:
        if candidate.get('region') not in {None, 'MS'}:
            continue
        state[slug(candidate['city'])].append(candidate)
    roster = []
    for city_key, candidates in sorted(state.items()):
        groups = []
        for row in candidates:
            phone_matches = [x for x in groups if row.get('phone') and row['phone'] in x['phones']
                             and not (row.get('street') and x['streets'] and norm(row['street']) not in x['streets'])]
            exact_name = [x for x in groups if norm(row['name']) in x['name_keys']
                          and (not row.get('phone') or not x['phones'] or row['phone'] in x['phones'])
                          and not (row.get('street') and x['streets'] and norm(row['street']) not in x['streets'])]
            match = phone_matches or exact_name
            if len(match) == 1:
                group = match[0]
            else:
                group = {'city_key': city_key, 'names': [], 'name_keys': set(), 'phones': set(),
                         'streets': set(), 'entries': [], 'ambiguous_merge_candidates': len(match)}
                groups.append(group)
            group['entries'].append(row)
            if row['name'] not in group['names']:
                group['names'].append(row['name'])
            group['name_keys'].add(norm(row['name']))
            if row.get('phone'):
                group['phones'].add(row['phone'])
            if row.get('street'):
                group['streets'].add(norm(row['street']))
        for i, group in enumerate(groups, 1):
            entries = group.pop('entries')
            group.pop('name_keys')
            group.update(id=f'{city_key}-{i:03}', city=next((x['city'] for x in entries if x.get('street')), city_key),
                         phones=sorted(group['phones']), streets=sorted(group['streets']),
                         discovery_sources=list(dict.fromkeys(row['source'] for row in entries)),
                         secondary_sites=list(dict.fromkeys(row['candidate_site'] for row in entries
                                                            if row.get('candidate_site'))),
                         source_entries=len(entries), disposition='queued')
            roster.append(group)
    return roster


if __name__ == '__main__':
    if not DETAIL.exists():
        capture()
    rows = read(DETAIL)
    result = identity_roster(rows)
    save(DIR / 'named-roster.json', {'directory_page_requests': len(rows),
         'directory_page_successes': sum(x['receipt'].get('status') == 200 for x in rows),
         'raw_branch_candidates': sum(len(x['rows']) for x in rows), 'deduped_candidate_groups': len(result),
         'roster': result})
    print(len(result))
