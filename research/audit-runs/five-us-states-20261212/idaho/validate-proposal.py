from pathlib import Path
import json
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent / 'vet-trial-matcher'
SANDBOX = ROOT / 'validation'
DATA = SANDBOX / 'data'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def key(row):
    return (row['country'],row['region'],row['city'],row['street'],row['name'])

def main():
    proposal=read(ROOT/'proposed-changes.json')
    for dir_path in (DATA,SANDBOX/'scripts'):
        dir_path.mkdir(parents=True,exist_ok=True)
    for filename in (
        'oncology_centers.json','oncology_centers_seed.json','oncology_centers_supplemental.json',
        'acvim_oncology_profiles.json','us_zip_centroids.json','oncology_care_distinct_sites.json',
    ):
        (DATA/filename).write_bytes(subprocess.check_output(['git','show','HEAD:data/'+filename],cwd=REPO))
    shutil.copyfile(REPO/'scripts/build_oncology_center_catalog.py',SANDBOX/'scripts/build_oncology_center_catalog.py')
    command=[sys.executable,str(SANDBOX/'scripts/build_oncology_center_catalog.py')]
    before_build=subprocess.run(command,cwd=SANDBOX,text=True,capture_output=True,check=True)
    before=read(DATA/'oncology_centers.json')['centers']
    supplemental=read(DATA/'oncology_centers_supplemental.json')
    edits={key(x['selector']):x['after'] for x in proposal['updates']}
    rows=supplemental['centers']
    for i,row in enumerate(rows):
        if key(row) in edits:
            rows[i]=edits.pop(key(row))
    rows.extend(edits.values())
    rows.extend(proposal['additions'])
    write(DATA/'oncology_centers_supplemental.json',supplemental)
    distinct_path=DATA/'oncology_care_distinct_sites.json'
    distinct=read(distinct_path)
    distinct['pairs'].extend(read(ROOT/'proposed-distinct-sites.json'))
    write(distinct_path,distinct)
    final_build=subprocess.run(command,cwd=SANDBOX,text=True,capture_output=True,check=True)
    after=read(DATA/'oncology_centers.json')['centers']

    def is_idaho(row):
        return row['country']=='USA' and row['region']=='ID'
    actual={r['source_id']:r for r in after if is_idaho(r)}
    expected={r['source_id']:r for r in proposal['additions']+[x['after'] for x in proposal['updates']]}
    assert actual.keys()==expected.keys(), (actual.keys()-expected.keys(),expected.keys()-actual.keys())
    for identity,row in actual.items():
        for field in ('name','street','city','phone','services','last_verified'):
            assert row[field]==expected[identity][field],(identity,field,row[field],expected[identity][field])
    assert [r for r in before if not is_idaho(r)]==[r for r in after if not is_idaho(r)]

    sys.path.insert(0,str(REPO/'seo'))
    import oncology_idaho
    oncology_idaho.ROOT=SANDBOX
    oncology_idaho.generate(ROOT/'preview')
    page=ROOT/'preview'/oncology_idaho.STATE_PATH/'index.html'
    result=page.read_text(encoding='utf-8')
    assert set(re.findall(r'data-source-id="([^"]+)"',result))==set(actual)
    assert result.count('class="ri-listing"')==len(actual)
    assert 'aria-label="On this page"' in result and 'rel="canonical"' in result
    schema_parser=re.findall(r'<script type="application/ld\+json">(.*?)</script>',result,re.S)
    schema=next(x for x in map(json.loads,schema_parser) if x.get('@type')=='ItemList')
    assert schema['numberOfItems']==len(actual)
    assert {entry['url'].rsplit('#',1)[-1] for entry in schema['itemListElement']}==set(actual)
    output=ROOT/'idaho-oncology-guide.html'
    shutil.copyfile(page,output)
    report={
        'baseline':proposal['baseline'],'source_rows_count':len(actual),
        'outside_Idaho_rows_preserved':len(after)-len(actual),
        'catalog_output':final_build.stdout.strip(),
        'baseline_output':before_build.stdout.strip(),
        'guide_identity_count':len(schema['itemListElement']),
        'tests':['isolated canonical catalog assembly','unrelated rows exact equality','exact IDs and service values','guide checksum by card identities','canonical metadata and ItemList coverage'],
    }
    write(ROOT/'validation.json',report)
    print(f'ID_ISOLATED_BUILD_OK mapped={len(actual)} unchanged_non_idaho={len(after)-len(actual)}')

if __name__ == '__main__':
    main()
