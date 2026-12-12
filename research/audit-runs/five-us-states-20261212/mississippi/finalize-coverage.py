import csv
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path.cwd()


def load(name):
    return json.loads((ROOT / name).read_text())


def key(name):
    return '-'.join(re.sub('[^a-z0-9 ]', '', name.lower()).split())


def write(name, payload):
    output = ROOT / name
    temporary = output.with_suffix('.tmp')
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(output)


def main():
    directories = load('directory-receipts.json')
    evidence = load('indexed-receipts.json')
    review = load('review.json')
    with (ROOT / 'county-followups.psv').open() as file:
        followups = {county: {'candidate_or_seats': candidate, 'disposition': note, 'sources': urls.split()}
                     for county, candidate, note, urls in csv.reader(file, delimiter='|') if county}
    city_indexes = {}
    for item in directories['directory_visits']:
        city = urlsplit(item['receipt']['url']).path.rstrip('/').split('/')[-1]
        if item['leads']:
            city_indexes.setdefault(city, []).append(item['receipt']['url'])

    geography = []
    for county in load('county-seats.json'):
        links = {seat: city_indexes[key(seat)] for seat in county['seats'] if key(seat) in city_indexes}
        record = county | {'directory_pages_with_seat_leads': links,
                           'discovery_status': 'county-seat directory screen' if links else 'targeted county web search'}
        if not links:
            record['targeted_followup'] = followups[county['county'].removesuffix(' County')]
        geography.append(record)

    coverage = {
        'run_id': 'ms-care-20261212',
        'territory': 'MS',
        'review_date': '2026-12-12',
        'county_scope': 'All 82 counties represented by county-seat directory screening or targeted web discovery.',
        'county_evidence': [
            'https://www.sos.ms.gov/sites/default/files/publications/County%20Offices%20and%20Directory_2026.pdf#page=1',
            'https://en.wikipedia.org/wiki/List_of_counties_in_Mississippi',
        ],
        'directories': {'receipt_file': 'directory-receipts.json',
                        'locality_pages_read': directories['locality_pages_read'],
                        'unique_locality_slugs_read_with_leads': len(city_indexes),
                        'raw_candidate_rows': directories['raw_candidate_rows']},
        'indexed': {'receipt_file': 'indexed-receipts.json', 'searches': len(evidence['searches']),
                    'body_read_locators': len(evidence['body_reads'])},
        'county_seat_directory_coverage': sum(bool(c['directory_pages_with_seat_leads']) for c in geography),
        'county_targeted_followup_coverage': sum('targeted_followup' in c for c in geography),
        'county_screening': geography,
        'structured_business_screen': ['Tupelo', 'Madison', 'Biloxi', 'Greenville', 'Clarksdale', 'Greenwood',
                                       'Natchez', 'Vicksburg'],
        'adjudications': {
            'evidence_record': 'review.json',
            'new_physical': review['new_physical'],
            'reviewed_physical': review['reviewed_physical'],
            'confirmed_chemotherapy_physical': review['branch_chemotherapy_confirmed'],
            'owner_preserved_chemotherapy_unconfirmed': 'The Pet Hospital – Parkway',
        },
        'external_referrals_checked': {
            'medical_oncology': ['https://www.medvet.com/location/mandeville/',
                                 'https://angelcare.vet/integrative-oncology/'],
            'external_beam': ['https://www.lsu.edu/vetmed/news/2024/linear_accelerator.php',
                              'https://www.vetmed.auburn.edu/clinical-services/bailey-small-animal-teaching-hospital/oncology/'],
        },
        'remaining': [
            'Directory scans contain duplicates and general practices. They do not represent primary clinical verification of every practice.',
            'Delta, southwest and east-central named candidate sites with generic procedure descriptions need branch-specific clinical evidence.',
            'Whether Mississippi State currently schedules veterinary radiation at the historical Starkville facility remains open.',
            'Chemotherapy location and clinician for Parkway, additional Hattiesburg/Petal protocols, and visiting or owner-bookable teleoncology require exact public verification.',
        ],
        'primary_census_complete': False,
    }
    assert len(geography) == 82
    assert coverage['county_seat_directory_coverage'] + coverage['county_targeted_followup_coverage'] == 82
    assert coverage['adjudications']['new_physical'] == 30
    write('coverage.json', coverage)
    print(f"coverage pass: {len(geography)} counties, {directories['locality_pages_read']} directory pages, "
          f"{len(evidence['searches'])} saved query receipts, {len(evidence['body_reads'])} indexed locators")


if __name__ == '__main__':
    main()
