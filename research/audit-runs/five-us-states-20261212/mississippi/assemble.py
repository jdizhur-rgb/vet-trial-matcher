import csv
import json
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path.cwd()
REPO = ROOT.parent / 'vet-trial-matcher'
DAY = '2026-12-12'
RUN = 'ms-care-20261212'
REF = f'research/audit-runs/{RUN}/review.json'
SPECIALTY = 'mississippi-state-university-animal-health-center'
PARKWAY = 'the-pet-hospital-parkway'
SERVICES = {'S': ['Surgery'], 'C': ['Local oncology care', 'Chemotherapy'],
            'L': ['Local oncology care'], 'SL': ['Surgery', 'Local oncology care']}


def load(path):
    return json.loads(path.read_text())


def save(filename, data):
    path = ROOT / filename
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(path)


def row_data(record):
    slug, name, street, city, postal, phone, service, official, contact, team, note = record
    urls = list(dict.fromkeys((official, urljoin(official, contact), urljoin(official, team))))
    if slug == 'animal-medical-center-iuka':
        urls.append('https://www.tishbiz.com/pets.php')
    return {'source_id': 'ms-' + slug, 'name': name, 'street': street, 'city': city, 'region': 'MS',
            'postal_code': postal, 'country': 'USA', 'phone': phone, 'website': official,
            'services': SERVICES[service], 'location_type': 'physical',
            'source': 'Mississippi care discovery; official veterinary procedure and branch material',
            'verification_url': official, 'supporting_urls': urls, 'availability_note': note,
            'verified_at': DAY, 'review_reference': REF, 'review_status': 'partial'}


def source_record(row):
    return {'id': row['source_id'], 'name': row['name'], 'source_type': 'center',
            'master_url': row['verification_url'], 'supporting_urls': row['supporting_urls'],
            'required_cadence': 'weekly', 'last_reviewed_at': DAY, 'last_review_run_id': RUN,
            'last_review_note': row['availability_note'], 'review_reference': REF,
            'last_result': 'partial', 'core_fields_sufficient': True, 'content_sufficient': False,
            'visit_method': 'Extended indexed official page bodies; native access represented separately'}


def current_rows():
    return {row['source_id']: row for row in load(REPO / 'data/oncology_centers_supplemental.json')['centers']
            if row.get('source_id') and row.get('country') == 'USA' and row.get('region') == 'MS'}


def updates(old):
    msu = old[SPECIALTY].copy()
    msu.update(
        last_verified=DAY,
        review_reference=REF,
        review_status='partial',
        availability_note=('Referral oncology in Starkville. The hospital describes onsite chemotherapy, usually '
                           'outpatient, and lists surgery and immunotherapy for canine melanoma. Confirm the '
                           'assigned clinician and current treatment options.'),
        clinician_review=('The university lists Rance Gamblin, Andrew Mackin and John Thomason under oncology. '
                          'Gamblin is DACVIM (Oncology) and left his former Ohio clinical practice. The published '
                          'faculty pages do not establish which clinician takes new referrals in Starkville.'),
        review_questions=['Which clinician currently sees new oncology referrals in Starkville?',
                          'Which melanoma immunotherapy and access route does the hospital currently offer?'],
    )
    msu['supporting_urls'] = list(dict.fromkeys(msu['supporting_urls'] + [
        'https://www.msstate.edu/newsroom/article/2022/10/msu-alumni-association-announces-2022-alumni-fellows',
        'https://assets.ctfassets.net/rt5zmd3ipxai/5DvvvKUuo96RJZKxOZIFc2/7532f98c069c5c4c4e3e2470f20c9bd5/RMG_Retirement_Client_Announcemnt.pdf',
    ]))
    parkway = old[PARKWAY].copy()
    parkway.update(review_reference=REF, review_status='partial',
                   availability_note=('The Parkway location lists cancer care and describes chemotherapy among '
                                      'potential treatment options. Ask whether chemotherapy for your pet is '
                                      'administered at Parkway, who provides it and whether it is available.'))
    return {SPECIALTY: {'before': old[SPECIALTY], 'after': msu},
            PARKWAY: {'before': old[PARKWAY], 'after': parkway}}


def render_guide(rows):
    er_id = 'ms-north-mississippi-pet-emergency'
    branch_id = 'ms-msu-animal-emergency-referral-flowood'
    groups = (
        ('Referral oncology and surgery', lambda row: row['source_id'] in {SPECIALTY, branch_id}),
        ('Local chemotherapy', lambda row: row['source_id'] not in {SPECIALTY, PARKWAY}
         and 'Chemotherapy' in row['services']),
        ('Chemotherapy availability to confirm', lambda row: row['source_id'] == PARKWAY),
        ('Local cancer consultations and surgery', lambda row: 'Local oncology care' in row['services']
         and 'Chemotherapy' not in row['services']),
        ('Tumor and mass removal', lambda row: 'Surgery' in row['services']
         and 'Local oncology care' not in row['services'] and row['source_id'] not in {SPECIALTY, branch_id, er_id}),
        ('After-hours emergency tumor care', lambda row: row['source_id'] == er_id),
    )
    sections = []
    shown = []
    for title, select in groups:
        sections.append(f'### {title}\n\n| Clinic | Contact | Care |\n| --- | --- | --- |')
        for row in sorted(filter(select, rows), key=lambda row: (row['city'], row['name'])):
            place = f"{row['street']}, {row['city']}, MS {row['postal_code']}"
            sections.append(f"| [{row['name']}]({row['website']}) | {place} · {row['phone']} | "
                            f"{row['availability_note']} |")
            shown.append(row['source_id'])
        sections.append('')
    assert sorted(shown) == sorted(row['source_id'] for row in rows)
    guide = (ROOT / 'guide-prose.md').read_text().replace('{{clinics}}', '\n'.join(sections))
    (ROOT / 'mississippi-guide.md').write_text(guide)


def main():
    with (ROOT / 'candidates.psv').open() as file:
        additions = [row_data(row) for row in csv.reader(file, delimiter='|') if row]
    zips = load(REPO / 'data/us_zip_centroids.json')['zips']
    for row in additions:
        if row['postal_code'] not in zips:
            row['coordinates_unknown'] = True
    old = current_rows()
    modified = updates(old)
    latest = [*additions, *(change['after'] for change in modified.values())]
    assert len({row['source_id'] for row in latest}) == len(latest)
    assert len({(row['street'], row['city'], row['phone']) for row in latest}) == len(latest)
    assert all(row['country'] == 'USA' and row['region'] == 'MS' for row in latest)
    assert all(len(row['postal_code']) == 5 and row['postal_code'].isdigit() for row in latest)
    save('proposed-changes.json', {'run_id': RUN, 'baseline': '6263da37717f8b5973c872040d53286ba80a7a6d',
                                  'territory': 'MS', 'review_date': DAY, 'additions': additions,
                                  'updates': modified, 'source_additions': list(map(source_record, additions)),
                                  'source_update_review_notes': {
                                      SPECIALTY: {'last_reviewed_at': DAY, 'last_result': 'partial',
                                                  'review_questions': modified[SPECIALTY]['after']['review_questions']},
                                      PARKWAY: {'last_reviewed_at': DAY, 'last_result': 'partial',
                                                'review_questions': ['Is chemotherapy currently given at Parkway?']}}})
    with (ROOT / 'named-gaps.psv').open() as file:
        gaps = [dict(candidate=name, disposition=disposition, explanation=reason, source_urls=urls.split())
                for name, disposition, reason, urls in csv.reader(file, delimiter='|') if name]
    save('review.json', {'run_id': RUN, 'territory': 'MS', 'review_date': DAY, 'completed': False,
                         'prior_onsite_records': len(old), 'reviewed_physical': len(latest),
                         'new_physical': len(additions), 'updated_physical': len(modified),
                         'chemotherapy_listings': sum('Chemotherapy' in row['services'] for row in latest),
                         'branch_chemotherapy_confirmed': sum('Chemotherapy' in row['services']
                                                              and row['source_id'] != PARKWAY for row in latest),
                         'coverage': 'coverage.json',
                         'confirmed_additions': [dict(id=row['source_id'], evidence=row['availability_note'],
                                                      urls=row['supporting_urls']) for row in additions],
                         'existing_reconciliation': [dict(id=key, evidence=value['after']['availability_note'],
                                                          urls=value['after']['supporting_urls'])
                                                     for key, value in modified.items()],
                         'unresolved': gaps})
    render_guide(latest)
    print(f'ms scope pass: {len(additions)} additions, {len(modified)} exact replacements, {len(latest)} guide cards')


if __name__ == '__main__':
    main()
