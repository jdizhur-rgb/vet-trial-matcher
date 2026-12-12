import concurrent.futures
import datetime
import hashlib
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlsplit

from lxml import html

OUT = Path(__file__).parent
HUBS = {
    "atlas": "https://thevetatlas.com/vets/new-mexico/",
    "petgrid": "https://petgrid.vet/vets/new-mexico",
    "locator": "https://petvetlocator.com/new-mexico/",
}
CITY = {
    "atlas": r"/vets/new-mexico/([a-z-]+)/?(?:\?page=\d+)?",
    "petgrid": r"/vets/new-mexico/([a-z-]+)/?",
    "locator": r"/new-mexico/([a-z-]+)/",
}
CLASS = lambda value: f'contains(concat(" ",normalize-space(@class)," ")," {value} ")'


def text(node):
    return " ".join(node.text_content().split()) if node is not None else ""


def pick(el, query):
    return next(iter(el.xpath(query)), None)


def request(url):
    if (urlsplit(url).hostname or "").removeprefix("www.") not in {"thevetatlas.com","petgrid.vet","petvetlocator.com"}:
        raise ValueError("Unexpected roster domain")
    when = datetime.datetime.now(datetime.timezone.utc).isoformat()
    cmd = ["curl", "-sS", "--max-time", "11", "--max-filesize", "4500000",
           "-w", "\n%{http_code}\n%{redirect_url}", url]
    p = subprocess.run(cmd,capture_output=True)
    payload, _, ending = p.stdout.rpartition(b"\n")
    payload, _, status = payload.rpartition(b"\n")
    ok = bool(payload and p.returncode == 0 and status == b"200")
    report = {"url":url,"status":int(status or 0),"native_fetch_utc":when,"bytes":len(payload),
              "sha256":hashlib.sha256(payload).hexdigest() if payload else None}
    if not ok:
        report["reason"] = p.stderr.decode(errors="replace")[:350] or (
            "Native response redirect retained without following automatically" if ending else "Non-200 or empty body")
    return report, html.fromstring(payload,base_url=url) if ok else None


def entries(source, city, url, document):
    card_class = {"atlas":"vt", "petgrid":"vt-clinic", "locator":"lc"}[source]
    values = []
    for card in document.xpath(f'//*[self::li or self::article or self::div][{CLASS(card_class)}][.//h3]'):
        heading = pick(card, ".//h3")
        if heading is None or (source=="locator" and not card.get("id")): continue
        telephone = pick(card, './/a[starts-with(@href,"tel:")]')
        if source=="atlas": address = pick(card,f'.//*[{CLASS("vt-addr")}]')
        elif source=="petgrid": address = pick(card,f'.//p[{CLASS("vt-line")}]')
        else: address = pick(card,f'.//*[{CLASS("lc-addr")} or {CLASS("addr")}]')
        hrefs = [a for a in card.xpath(".//a[@href]") if a.get("href").startswith(("https://","http://")) and re.search(r"website|visit site",text(a),re.I)]
        profile = pick(heading,'.//a[@href]')
        values.append({
            "directory":source, "city_key":city, "name":text(heading), "roster_url":url,
            "phone":telephone.get("href")[4:] if telephone is not None else "",
            "street_hint":text(address),"website_hint":hrefs[0].get("href") if hrefs else "",
            "profile":urljoin(url,profile.get("href")) if profile is not None else "",
        })
    return values


def save(path,data):
    (OUT/path).write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")


if __name__ == "__main__":
    targets = {}
    receipts = []
    rows = []
    for source,hub in HUBS.items():
        receipt,doc = request(hub)
        receipts.append(receipt)
        if doc is None: continue
        for a in doc.xpath('//a[@href]'):
            path = urldefrag(a.get("href")).url
            m = re.fullmatch(CITY[source],path)
            if m:
                targets[urljoin(hub,path)] = source,m[1]
    completed = set()
    for passno in range(2):
        pending = [url for url in targets if url not in completed]
        with concurrent.futures.ThreadPoolExecutor(max_workers=18) as pool:
            for (receipt,doc) in pool.map(request,pending):
                url = receipt["url"]
                source,city=targets[url]
                completed.add(url)
                if doc is not None:
                    packed=entries(source,city,url,doc)
                    receipts.append({**receipt,"directory":source,"city_key":city,"row_count":len(packed)})
                    rows.extend(packed)
                    for a in doc.xpath('//a[@href]'):
                        path=urldefrag(a.get("href")).url
                        if "?page=" in path and re.fullmatch(CITY[source],path):
                            targets[urljoin(url,path)]=source,city
                else:
                    receipts.append({**receipt,"directory":source,"city_key":city})
        save("raw-roster.json",rows)
        save("roster-fetches.json",receipts)
    for source in HUBS:
        print(source,len([r for r in rows if r["directory"]==source]),len({r["city_key"] for r in rows if r["directory"]==source}))
