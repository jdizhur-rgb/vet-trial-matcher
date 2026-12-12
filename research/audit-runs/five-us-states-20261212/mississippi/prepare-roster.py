import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from runpy import run_path

m = run_path('named-roster.py')
norm = m['norm']
phone = m['phone']
slug = m['slug']
load = lambda name: json.loads(Path(name).read_text())

NOISE = re.compile(r'\b(human|hospice|home health|home care|realty|appraisal|farm|retriever|goldens|danes|persians|grooming|show stable|spay neuter|quick tag|pet parlor|water association|equine|horse dentistry|stockman)\b', re.I)
SECONDARY = ('withcherry.com', 'hub.biz', 'angieslist.com', 'petsfirstchoice.com', 'myvetstoreonline.pharmacy',
             'vetpulse.ai', 'petfinder.com', 'facebook.com', 'instagram.com', 'yelp.com', 'localitybiz.com', 'yellowpages.com',
             'keeq.io', 'edan.io', 'linktr.ee', 'google.com', 'maps.app.goo.gl', 'carecredit.com', 'vetlocator.com',
             'thevetatlas.com', 'petgrid.vet', 'wellness.com', 'plaсeweb.site', 'carevethealth.com', 'bbb.org',
             'pawlicy.com', 'nextdoor.com', 'wixsite.com')
NOISE_EXCEPT = {'gautier-003','gulfport-008','pearl-003','poplarville-005','richland-001','verona-002'}


def likely_owned(url):
    host = (urlsplit(url).hostname or '').lower().removeprefix('www.')
    return host and not any(host == suffix or host.endswith('.' + suffix) for suffix in SECONDARY)


def main():
    roster = load('named-roster.json')['roster']
    priority = load('priority-named-review.json')
    proposal = load('proposed-changes.json')
    verified = proposal['additions'] + [x['after'] for x in proposal['updates'].values()] + load('supplemental-proposed-changes.json')['additions']
    known = {}
    for clinic in verified:
        known.setdefault(phone(clinic['phone']), []).append(clinic)
    priorities = {(slug(x['city']), norm(x['name'])): x for x in priority}
    by_phone = {}
    for row in roster:
        for tel in row['phones']:
            by_phone.setdefault(tel, []).append(row)

    for row in roster:
        names = {norm(n) for n in row['names']}
        if all(NOISE.search(n) for n in row['names']) and row['id'] not in NOISE_EXCEPT:
            row.update(disposition='out_of_companion_oncology_scope',
                       note='Directory identity indicates human care, equine-only care or a nonclinical service.')
            continue
        approved = next((x for tel in row['phones'] for x in known.get(tel, ())
                         if norm(x['name']) in names or (row['city_key'] == slug(x['city']) and
                         any(norm(n) in norm(x['name']) or norm(x['name']) in norm(n) for n in row['names']))), None)
        if approved and (not row['streets'] or norm(approved['street']) in row['streets']
                         or len(by_phone.get(phone(approved['phone']), [])) == 1):
            row.update(disposition='confirmed_existing_or_proposed', note='Matches verified catalog scope.',
                       catalog_source_id=approved['source_id'], official_url=approved['verification_url'])
            continue
        decided = next((priorities[(row['city_key'], n)] for n in names if (row['city_key'], n) in priorities), None)
        if decided:
            row.update(disposition=decided['disposition'], named_review_index=decided['index'],
                       note=decided['assessment'])
            continue
        owned = [u for u in row['secondary_sites'] if likely_owned(u)]
        row.update(owned_url_hints=owned)
    return roster


if __name__ == '__main__':
    roster = main()
    m['save'](Path('named-roster-ledger.json'), roster)
    print(len(roster), sum(x['disposition'] == 'queued' for x in roster))
