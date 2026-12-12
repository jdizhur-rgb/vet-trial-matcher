"""Produce a state-scoped proposal from verified Montana clinic evidence."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
from subprocess import check_output

HERE = Path(__file__).resolve().parent
REPO = HERE.parent / 'vet-trial-matcher'
DAY = '2026-12-12'
RUN = 'mt-care-20261212'
REFERENCE = f'research/audit-runs/{RUN}/review.json'
BASELINE = '6263da37717f8b5973c872040d53286ba80a7a6d'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def read_baseline(path):
    return json.loads(check_output(['git', 'show', f'{BASELINE}:{path}'], cwd=REPO))


def write(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def proposed_additions():
    for text in (HERE / 'accepted-evidence.psv').read_text(encoding='utf-8').splitlines():
        identity, name, street, city, zip_code, phone, services, master, supporting, note = text.split('|')
        row = {
            'source_id': identity, 'name': name, 'street': street, 'city': city, 'region': 'MT',
            'country': 'USA', 'postal_code': zip_code, 'phone': phone, 'website': master,
            'services': services.split(';'), 'verification_url': master, 'supporting_urls': supporting.split(),
            'latitude': None, 'longitude': None, 'last_verified': DAY, 'audit_run_id': RUN,
            'source': 'Verified public clinic service and contact evidence', 'review_reference': REFERENCE,
            'availability_note': note,
        }
        if city:
            row.update(coordinates_unknown=True, coordinate_source='Exact facility coordinates were not verified.')
        else:
            row.update(location_type='mobile', service_area='Bitterroot Valley, Missoula County and nearby communities')
        if identity == 'mt-sentinel-veterinary-specialists-emergency':
            row['oncology_clinicians'] = [{
                'name': 'Melanie McMahon', 'credentials': 'DVM, MS, DACVIM (Oncology)',
                'specialty': 'Medical oncology', 'scope': 'branch-listed; appointment assignment not guaranteed',
                'evidence_url': 'https://www.sentinelvse.com/staff/',
            }]
        if identity == 'mt-montana-veterinary-specialists-helena':
            row['clinicians'] = ['Britt Culver, DVM, DACVIM (Small Animal Internal Medicine)']
        yield row


def proposed_updates(base):
    updated = deepcopy(base)
    bridger = updated['bridger-veterinary-specialists']
    bridger['services'].append('Surgery')
    bridger['availability_note'] = (
        'The Bozeman referral hospital administers chemotherapy and radiation therapy. It lists '
        'medical oncologist Patrick Khalife and radiation oncologist Blaise Burke. Its dental service '
        'lists oral tumor removal. Ask about the proposed treatment and appointment.'
    )
    bridger['supporting_urls'].append('https://www.bridgervetspecialists.com/services/dental.html')
    bridger['unconfirmed_services_note'] = (
        'The hospital discusses electrochemotherapy and immunotherapy. '
        'Local delivery of these options and case-specific radiation technique are unconfirmed.'
    )
    mission = updated['mission-valley-veterinary-clinic']
    mission['services'].append('Surgery')
    mission['supporting_urls'].append('https://www.missionvalleyvetclinicmt.com/small-animal-services.pml')
    mission['availability_note'] = (
        'The Ronan practice lists chemotherapy and mass-removal surgery. Ask about the '
        'treatment and appointment. It also makes house calls. Confirm where treatment would take place.'
    )
    vca = updated['vca-amherst-animal-hospital']
    vca['services'].append('Surgery')
    vca['supporting_urls'].append('https://vcahospitals.com/amherst/services/primary-care/general-surgery')
    vca['availability_note'] = (
        'The Butte branch lists local oncology care and lump removal with biopsy. '
        'Ask which cancer treatments it currently delivers and who would see your pet.'
    )
    for row in updated.values():
        row.update(last_verified=DAY, audit_run_id=RUN, review_reference=REFERENCE)
    return updated


def source_change(new, old, native):
    identity = new['source_id']
    row = deepcopy(old) if old else {
        'id': identity, 'name': new['name'], 'source_type': 'center', 'required_cadence': 'weekly',
    }
    master = new.get('verification_url') or new['website']
    receipt = native.get(master)
    row.update(master_url=master, supporting_urls=new['supporting_urls'], working_url=master,
               last_checked=DAY, last_reviewed_at=DAY, last_run_id=RUN, last_review_run_id=RUN,
               last_review_note=new['availability_note'], review_reference=REFERENCE,
               core_fields_sufficient=True, content_sufficient=True, last_result='success',
               visit_method='Clinic-owned source bodies and corroborating sources reviewed. Date-only catalog precision.')
    for key in ('last_checked_at', 'fingerprint_method', 'fingerprint_sha256', 'http_status'):
        row.pop(key, None)
    if receipt and receipt.get('status') == 200 and receipt.get('signals'):
        row.update(last_checked_at=receipt['attempted_at'], http_status=200,
                   fingerprint_sha256=receipt['sha256'], fingerprint_method='Native HTTP response body SHA-256')
    if identity in {'bridger-veterinary-specialists', 'vca-amherst-animal-hospital',
                    'mt-sentinel-veterinary-specialists-emergency', 'mt-i-kare-veterinary-service',
                    'mt-hardaway-veterinary-hospital-belgrade'}:
        row.update(last_result='partial', needs_recheck=True)
    if identity == 'mt-hardaway-veterinary-hospital-belgrade':
        row.update(visit_method='Extended indexed clinic-authored service body and live branch identity reviewed.',
                   last_review_note=new['availability_note'] + ' The native route returned a shorter clinic overview.')
    return {'id': identity, 'old': old, 'new': row}


def main():
    centers = read_baseline('data/oncology_centers.json')['centers']
    sources = {row['id']: row for row in read_baseline('data/oncology_care_source_inventory.json')['sources']}
    native = {row['requested_url']: row for row in read(HERE / 'primary-native-receipts.json')}
    old = {row['source_id']: row for row in centers if row.get('country') == 'USA' and row.get('region') == 'MT'}
    updated = proposed_updates(old)
    additions = list(proposed_additions())
    finalized = [*updated.values(), *additions]
    assert len(finalized) == len({row['source_id'] for row in finalized})
    assert not {row['source_id'] for row in additions} & {row.get('source_id') for row in centers}
    physical = [row for row in finalized if row.get('location_type', 'physical') == 'physical']
    mobile = [row for row in finalized if row.get('location_type') == 'mobile']
    services = Counter(service for row in physical for service in row['services'])
    coverage = read(HERE / 'secondary-city-rosters.json')
    county = read(HERE / 'county-search-receipt.json')
    assert len(county['counties']) == len({item['county'] for item in county['counties']}) == 56
    rosters = [row for row in coverage['municipalities'] if row.get('status') == 200]
    links = {url for row in rosters for url in row['directory_links']}
    unresolved = read(HERE / 'remaining.json')
    write('review.json', {
        'run_id': RUN, 'territory': 'MT', 'review_date': DAY, 'completed': False,
        'baseline_sha': BASELINE, 'baseline_physical': len(old),
        'final_proposed_physical': len(physical), 'final_proposed_mobile': len(mobile),
        'proposed_added': len(additions), 'proposed_updated': len(updated), 'physical_services': services,
        'coverage': {
            'county_discovery_queries': len(county['counties']), 'vet_locator_municipality_pages_read': len(rosters),
            'vet_locator_distinct_directory_links_seen': len(links), 'native_primary_attempts': len(native),
            'native_http_200_count': sum(row.get('status') == 200 for row in native.values()),
            'other_discovery_layers': [
                'Local business results in Montana markets as secondary leads',
                'VCA national branch directory and Montana branch-specific pages',
                'Professional specialty directories, manufacturer locator, local news and chamber sources',
                'BringFido and Animal Shelter secondary directories, practice-owned pages and maps',
            ],
        },
        'confirmed_additions': [
            {'id': row['source_id'], 'clinic': row['name'], 'evidence': row['availability_note'],
             'urls': [row['verification_url'], *row['supporting_urls']]} for row in additions
        ],
        'existing_reconciliation': [
            {'id': key, 'old_services': old[key]['services'], 'new_services': record['services'],
             'availability': record['availability_note']} for key, record in updated.items()
        ],
        'unresolved': unresolved,
        'limits': [
            'County query coverage and directory URLs are discovery coverage. They do not certify each licensed practice or its services.',
            'Search and evidence receipts are preserved with their scope and dates.',
            'No clinical appointment, capability by tumor, protocol, individual provider, live service or credential was verified by calling.',
            'Direct delivery of ECT, mobile chemotherapy and a dedicated Montana owner-to-specialist telemedicine service remain unconfirmed.',
        ],
    })
    write('proposed_changes.json', {
        'run_id': RUN, 'territory': 'MT', 'review_date': DAY,
        'care': [{'id': row['source_id'], 'old': old.get(row['source_id']), 'new': row} for row in finalized],
        'sources': [source_change(row, sources.get(row['source_id']), native) for row in finalized],
    })
    write('draft_catalog.json', {'centers': sorted(finalized, key=lambda row: (row['city'], row['name']))})


if __name__ == '__main__':
    main()
