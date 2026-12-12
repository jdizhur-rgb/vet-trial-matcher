from collections import Counter
from pathlib import Path
import csv
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent / 'vet-trial-matcher'
REVIEW_DATE = '2026-12-12'
RUN_ID = 'id-care-20261212'
REVIEW = f'research/audit-runs/{RUN_ID}/review.json'

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def baseline(path):
    return json.loads(subprocess.check_output(['git','show','HEAD:'+path],cwd=REPO,text=True))

def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

def normalized_url(url):
    return url.rstrip('/').replace('://www.', '://')

def native_receipts():
    names = ('primary-branch-reads.json','directory-owned-homepages.json','directory-discovered-services.json')
    entries = [r for name in names if (path:=ROOT/'receipts'/name).exists() for r in load(path)]
    return {normalized_url(r['url']): r for r in entries if r.get('status') == 200}

def additions(native):
    centroids = baseline('data/us_zip_centroids.json')['zips']
    result = []
    with (ROOT / 'clinic-rows.tsv').open(encoding='utf-8') as source_file:
        for identity, name, street, city, zip_code, phone, URL, related, services, note in csv.reader(source_file, delimiter='\t'):
            receipt = native.get(normalized_url(URL))
            row = {
                'source_id': identity,
                'name': name,
                'street': street,
                'city': city,
                'region': 'ID',
                'postal_code': zip_code,
                'country': 'USA',
                'phone': phone,
                'website': URL,
                'services': services.split('|'),
                'source': 'Public branch care-service and contact review',
                'verification_url': URL,
                'supporting_urls': related.split('|') if related else [],
                'availability_note': note,
                'last_verified': REVIEW_DATE,
                'audit_run_id': RUN_ID,
                'review_reference': REVIEW,
            }
            if receipt:
                row['checked_at'] = receipt['checked_at']
            else:
                row['source'] = 'Reviewed clinic-authored indexed service and contact material; current native access may vary'
            point = centroids.get(zip_code)
            if point and point.get('region') == 'ID':
                row.update(latitude=point['latitude'],longitude=point['longitude'],
                           coordinate_source='Existing approximate ZIP centroid.')
            else:
                row.update(latitude=None,longitude=None,coordinates_unknown=True,
                           coordinate_source='Exact building coordinates and a catalog ZIP centroid were not verified.')
            result.append(row)
    return result

def updates(current, native):
    ids = {r['name']:r for r in current if r['region']=='ID' and r['country']=='USA'}
    settings = {
        'WestVet Boise': {
            'source_id':'id-westvet-boise',
            'verification_url':'https://www.medvet.com/location/westvet-boise/',
            'source':'Official branch service and physician roster, individual doctor profiles and ACVIM directory',
            'supporting_urls':[
                'https://www.medvet.com/doctor/carrie-hume/',
                'https://www.medvet.com/doctor/kristine-walters/',
                'https://www.medvet.com/refer-a-patient/',
                'https://www.medvet.com/specialty/medical-oncology/',
                'https://www.vetspecialists.com/vet-detail/?animals=dog&specs=Onco&country=United%20States&page=46&id=7651f9f5-002b-44e1-9850-590beda4b522',
                'https://www.vetspecialists.com/vet-detail/?animals=dog&specs=Onco&country=United%20States&page=46&id=df28f4bc-7990-4ad1-9d13-c6093ba4fd63',
            ],
            'availability_note':'The Garden City hospital lists board-certified medical oncologists Carrie Hume and Kristine Walters. Confirm the referral, assigned oncologist and availability of the proposed treatment.',
            'clinician_review':'Official Boise roster and individual profiles list Carrie Hume, VMD, DACVIM (Oncology), and Kristine Walters, DVM, DACVIM (Oncology).',
        },
        'Countryside Veterinary Hospital': {
            'source_id':'id-countryside-veterinary-hospital-idaho-falls',
            'services':['Local oncology care','Chemotherapy','Surgery'],
            'supporting_urls':['https://www.cvhvets.com/services/'],
            'source':'Official Idaho Falls cancer-treatment and surgery descriptions',
            'availability_note':'The Idaho Falls team describes giving chemotherapy for lymphoma and selected cancers and removing cancerous masses when appropriate.',
        },
        'VCA Kootenai Animal Hospital': {
            'source_id':'id-vca-kootenai-animal-hospital',
            'verification_url':'https://vcahospitals.com/kootenai/services/advanced-care/chemotherapy',
            'supporting_urls':[
                'https://vcahospitals.com/kootenai/services/advanced-care/oncology',
                'https://vcahospitals.com/kootenai/services/primary-care/general-surgery',
                'https://vcahospitals.com/-/sitemap/sitemap-hospitals-idaho.xml',
            ],
            'services':['Local oncology care','Chemotherapy','Surgery'],
            'source':'Official branch service pages and current location-specific sitemap',
            'availability_note':'This Post Falls clinic lists chemotherapy plus lump removal and biopsy. Ask what treatments the branch currently gives.',
        },
    }
    results = []
    for name, fields in settings.items():
        before = ids[name]
        after = {**before, **fields, 'last_verified':REVIEW_DATE,
                 'audit_run_id':RUN_ID,'review_reference':REVIEW}
        receipt = native.get(normalized_url(after['verification_url']))
        if receipt:
            after['checked_at'] = receipt['checked_at']
        results.append({
            'selector':{k:before[k] for k in ('name','country','region','city','street')},
            'before':before,'after':after,
        })
    return results

def main():
    current = baseline('data/oncology_centers.json')['centers']
    native = native_receipts()
    inserts = additions(native)
    edits = updates(current, native)
    state = [u['after'] for u in edits] + inserts
    ids = {r['source_id'] for r in state}
    assert len(ids) == len(state)
    assert not ids.intersection(row.get('source_id') for row in current if row.get('country')!='USA' or row.get('region')!='ID')
    fingerprints={(re.sub(r'[^a-z0-9]','',r['name'].lower()),r['postal_code']) for r in state}
    assert len(fingerprints) == len(state)
    assert len({r['phone'] for r in state})==len(state)
    assert all(re.fullmatch(r'\d{3}-\d{3}-\d{4}',r['phone']) and r['verification_url'].startswith('https://') for r in state)
    assert all(r['country']=='USA' and r['region']=='ID' for r in state)
    counts=dict(sorted(Counter(s for row in state for s in row['services']).items()))
    write(ROOT/'proposed-changes.json',{
        'run_id':RUN_ID,'territory':'ID','review_date':REVIEW_DATE,
        'baseline':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),
        'edits_target':'data/oncology_centers_supplemental.json',
        'additions':inserts,'updates':edits,'proposed_physical_count':len(state),'services':counts,
    })
    data = ROOT/'preview-catalog/data'
    data.mkdir(parents=True,exist_ok=True)
    write(data/'oncology_centers.json',{'centers':state})
    print(f'ID_PROPOSAL_OK additions={len(inserts)} updated={len(edits)} groups={counts}')

if __name__=='__main__':
    main()
