"""Capture original directory identities and retry transiently unread service URLs."""
from concurrent.futures import ThreadPoolExecutor
from html import unescape
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

from collect import fetch, page, SHELTER

ROOT=Path(__file__).resolve().parent
OUT=ROOT / 'continuation'
RECEIPTS=ROOT / 'receipts'

def read(path):
    return json.loads(path.read_text())

def write_rows(name, rows, worker):
    target=OUT / (name + '.jsonl')
    attempted={json.loads(line).get('url') for line in target.read_text().splitlines() if line} if target.exists() else set()
    with target.open('a',encoding='utf-8') as output:
        for row in worker.map(rows, attempted):
            output.write(json.dumps(row,ensure_ascii=False)+'\n')
            output.flush()

def atlas(url):
    receipt, html=fetch(url)
    output={}
    for tag in re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',html,re.S):
        try:
            item=json.loads(tag)
        except json.JSONDecodeError:
            continue
        if isinstance(item,dict) and item.get('@type')=='VeterinaryCare':
            output={k:item[k] for k in ('name','address','telephone','geo') if k in item}
            break
    urls=set()
    for link,title in re.findall(r'<a\b[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',html,re.S):
        if re.fullmatch(r'(?i)(?:Visit (?:our |their )?)?(?:Official )?Website',re.sub(r'<[^>]+>','',title).strip()):
            urls.add(unescape(link))
    output['directory_website_candidates']=sorted(urls)
    return {**receipt,**output}

def shelter(url):
    receipt, html=fetch(url)
    records=[]
    pattern=r'<div class="veterinarian">\s*<a href="([^"]+)"><strong>(.*?)</strong></a>\s*<div class="vet-meta"><span class="city">(.*?)</span>, <span class="state">(.*?)</span>'
    for link,name,city,region in re.findall(pattern,html,re.S):
        if match:=re.search(r'\bID\W+(83\d{3})',unescape(region)):
            records.append({'name':unescape(name).strip(),'city':unescape(city).strip(),'zip':match[1],'detail':urljoin(url,link)})
    return {**receipt,'records':records}

def shelter_detail(url):
    receipt, html=fetch(url)
    text=lambda a: re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>',' ',a))).strip()
    candidate=[]
    for link,title in re.findall(r'<a\b[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',html,re.S):
        if 'website' in text(title).lower() and urlparse(link).netloc not in ('www.animalshelter.org','animalshelter.org'):
            candidate.append(unescape(link))
    visible=text(re.sub(r'<(?:script|style)\b[^>]*>.*?</(?:script|style)>',' ',html,flags=re.S|re.I))
    phone=re.search(r'\bPhone:\s*(\(?\d{3}\)?[ .-]+\d{3}[ .-]+\d{4})',visible,re.I)
    return {**receipt,'telephone':phone[1] if phone else None,'directory_website_candidates':list(dict.fromkeys(candidate))}

def run_phase(label, urls, function, limit):
    file=OUT / (label+'.jsonl')
    done={json.loads(line).get('url') for line in file.read_text().splitlines()} if file.exists() else set()
    with file.open('a',encoding='utf-8') as out, ThreadPoolExecutor(max_workers=limit) as pool:
        count=0
        for result in pool.map(function,dict.fromkeys(url for url in urls if url not in done)):
            out.write(json.dumps(result,ensure_ascii=False)+'\n')
            out.flush()
            count+=1
    print(label,count,flush=True)

def main():
    OUT.mkdir(exist_ok=True)
    phase=sys.argv[1]
    if phase=='atlas':
        directory=read(RECEIPTS/'directories.json')
        urls=[row['url'] for city in directory['cities'] if city['directory']=='atlas' for row in city['rows']]
        run_phase('atlas-detail',urls,atlas,10)
    elif phase=='shelter':
        run_phase('animal-shelter-roster',SHELTER,shelter,3)
        pages=(OUT/'animal-shelter-roster.jsonl').read_text().splitlines()
        run_phase('animal-shelter-detail',[r['detail'] for line in pages for r in json.loads(line).get('records',[])],shelter_detail,8)
    elif phase=='reread':
        receipts=[read(RECEIPTS/f'{n}.json') for n in ('primary-branch-reads','directory-owned-homepages','directory-discovered-services')]
        urls=[r['url'] for records in receipts for r in records if 'timed out' in r.get('error','').lower()]
        run_phase('native-transient-retry',urls,page,5)

if __name__=='__main__':
    main()
