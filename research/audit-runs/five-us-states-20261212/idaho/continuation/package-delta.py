from pathlib import Path
import csv
import json
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parent
STATE=ROOT.parent
REPO=STATE.parent / 'vet-trial-matcher'
REVIEW='research/audit-runs/idaho-continued-20261212/review.json'

def canon(url):
    parts=urlparse(url)
    return ((parts.hostname or '').removeprefix('www.'), parts.path.rstrip('/'))

def main():
    native={}
    for path in [STATE/'receipts'/f'{name}.json' for name in ('primary-branch-reads','directory-owned-homepages','directory-discovered-services')]:
        for row in json.loads(path.read_text()):
            if row.get('status')==200 and 'clinical_signals' in row:
                native[canon(row['url'])]=row
    for line in (ROOT/'native-transient-retry.jsonl').read_text().splitlines():
        row=json.loads(line)
        if row.get('status')==200:
            native[canon(row['url'])]=row
    rows=[]
    present=json.loads((REPO/'data/oncology_centers.json').read_text())['centers']
    idaho=[r for r in present if r['country']=='USA' and r['region']=='ID']
    assert len(idaho)==49 and all(r.get('source_id') for r in idaho)
    for fields in csv.reader((ROOT/'verified-additions.tsv').open(),delimiter='\t'):
        identity,name,street,city,zipcode,phone,url,supporting,tags,note=fields
        row={'source_id':identity,'name':name,'street':street,'city':city,'region':'ID','postal_code':zipcode,'country':'USA',
             'phone':phone,'website':url,'services':tags.split('|'),'verification_url':url,'supporting_urls':supporting.split('|'),
             'source':'Clinic-authored procedure and location sources','availability_note':note,
             'latitude':None,'longitude':None,'coordinates_unknown':True,
             'coordinate_source':'Exact facility coordinates were not independently verified.',
             'last_verified':'2026-12-12','audit_run_id':'idaho-continued-20261212','review_reference':REVIEW}
        if visit:=native.get(canon(url)):
            row['checked_at']=visit['checked_at']
        else:
            row['source']='Reviewed clinic-authored indexed service and contact pages; date-only precision.'
        rows.append(row)
    assert not {r['source_id'] for r in idaho}&{r['source_id'] for r in rows}
    assert not {r['phone'] for r in idaho}&{r['phone'] for r in rows}
    assert len({r['source_id'] for r in rows})==len(rows)
    result={'territory':'ID','baseline':'96497cf1','baseline_idaho_count':len(idaho),'review_date':'2026-12-12',
            'additions':rows,'updates':[]}
    (ROOT/'catalog-delta.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('ID_CONTINUATION_DELTA',len(rows))
if __name__=='__main__':
    main()
