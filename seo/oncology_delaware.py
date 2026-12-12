#!/usr/bin/env python3
"""Render the Delaware veterinary cancer care guide from catalog records."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_massachusetts import service_listing
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = 'veterinary-oncology/delaware'
URL = f'{g.SITE}/{STATE_PATH}/'
TITLE = 'Veterinary oncology and cancer care in Delaware'
DESCRIPTION = ('Find veterinary oncologists, chemotherapy and tumor surgery for dogs and cats '
               'in Delaware, with clinic contacts and nearby radiation therapy options.')


def state_rows():
    catalog = json.loads((ROOT / 'data/oncology_centers.json').read_text(encoding='utf-8'))
    return sorted(
        (row for row in catalog['centers'] if row['country'] == 'USA' and row['region'] == 'DE'),
        key=lambda row: (row['city'], row['name']),
    )


def generate(root):
    rows = state_rows()
    assert rows and all(row['source_id'] and row['website'] and row['last_verified'] for row in rows)
    physical = [row for row in rows if row.get('location_type', 'physical') == 'physical']
    mobile = [row for row in rows if row.get('location_type') == 'mobile']
    network = [row for row in rows if row.get('location_type') == 'network']
    assert len(physical) + len(mobile) + len(network) == len(rows)
    restricted = [row for row in physical if row.get('accepting_new_patients') is False
                  or row.get('restricted_access')]
    oncology = [row for row in physical if 'Medical oncology' in row['services'] and row not in restricted]
    chemo = [row for row in physical if 'Chemotherapy' in row['services']]
    local_chemo = [row for row in chemo if row not in oncology and row not in restricted]
    local = [row for row in physical if row not in oncology and row not in local_chemo and row not in restricted]
    listing_counts = [f'<strong>{len(physical)} clinic locations</strong>', f'{len(chemo)} list chemotherapy']
    if mobile:
        listing_counts.append(f'{len(mobile)} mobile or visiting service' + ('' if len(mobile) == 1 else 's'))
    if network:
        listing_counts.append(f'{len(network)} network contact' + ('' if len(network) == 1 else 's'))
    groups = (
        ('oncology', 'Dedicated veterinary oncology', oncology, listing),
        ('chemotherapy', 'Local chemotherapy', local_chemo, listing),
        ('local-surgery', 'Local cancer care and tumor surgery', local, listing),
        ('mobile-care', 'Mobile and visiting services', mobile, service_listing),
        ('network-contacts', 'Network contacts', network, service_listing),
        ('restricted-access', 'Locations with access restrictions', restricted, listing),
    )
    sections, links, ordered = [], [], []
    for anchor, heading, records, render in groups:
        if records:
            ordered.extend(records)
            links.append(f'<a href="#{anchor}">{heading}</a>')
            cards = ''.join(render(row) for row in records)
            sections.append(
                f'<section id="{anchor}"><h2>{heading}</h2><div class="ri-listings">{cards}</div></section>'
            )

    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / Delaware</p>
<h1>{TITLE}</h1>
<p class="lead">Where to find a veterinary oncologist, local chemotherapy or tumor surgery for dogs and cats in Delaware. The listings show what each clinic publishes about the care it provides and how to contact it.</p>
<div class="ri-summary"><p>{' · '.join(listing_counts)}</p>
<nav aria-label="On this page">{''.join(links)}<a href="#radiation-and-trials">Radiation therapy and clinical trials</a></nav></div>
<section><h2>Specialist oncology and local chemotherapy</h2>
<p>BluePearl Christiana in Newark lists board-certified veterinary oncologists and chemotherapy. Haven Lake Animal Hospital in Milford offers injectable and oral chemotherapy and can coordinate care with an outside oncologist. If treatment will be shared between clinics, ask who will prescribe and give the medication, review bloodwork and handle problems between visits. <a href="https://bluepearlvet.com/hospital/christiana-de/specialties-services/oncology/">BluePearl Christiana oncology</a> · <a href="https://www.havenlakeanimalhospital.com/cancer-care.pml">Haven Lake cancer care</a></p>
</section>
<section><h2>Local and lower-cost surgery</h2>
<p>Humane Animal Partners lists reduced-rate mass removal at its Wilmington and Stanton/Christiana clinics. A consultation or a referral from a veterinarian is required. For any local surgery, ask whether the clinic can handle the particular mass, whether it sends tissue for pathology and when it refers patients to a specialist surgeon. <a href="https://www.humaneanimalpartners.org/services/special-surgery/">Humane Animal Partners surgery</a></p></section>
{''.join(sections)}
<section id="radiation-and-trials"><h2>Radiation therapy and clinical trials</h2>
<p>BluePearl Christiana mentions radiation therapy in its oncology overview. Ask the Newark team which hospital would deliver it before scheduling. Three centers that publish on-site treatment are BluePearl’s CyberKnife Cancer Center in Malvern, Pennsylvania, Penn Vet’s Ryan Hospital in Philadelphia and Veterinary Radiation Oncology of the Chesapeake in Annapolis, Maryland. Ask about referral requirements, the planning visit and the expected number of trips. <a href="https://bluepearlvet.com/hospital/bluepearl-veterinary-cyberknife-cancer-center/">BluePearl Malvern CyberKnife</a> · <a href="https://www.vet.upenn.edu/ryan-hospital/clinical-services/comprehensive-cancer-care/radiation-oncology/">Penn Vet radiation oncology</a> · <a href="https://vroccvrc.com/">Veterinary Radiation Oncology of the Chesapeake</a></p>
<p>Use the <a href="/matcher/centers/">oncology care finder</a> to compare clinics by ZIP code and service. The <a href="/matcher/">clinical trial finder</a> searches treatment studies by diagnosis.</p></section>
<div class="ri-notice"><p><strong>Directory coverage.</strong> The Delaware public-source review was conducted on December 12, 2026. Individual clinic records show their own review dates. Confirm the service, intake requirements, availability and costs directly with the clinic.</p></div></div>'''
    schema = {
        '@context': 'https://schema.org', '@type': 'ItemList', 'name': TITLE,
        'numberOfItems': len(ordered),
        'itemListElement': [
            {'@type': 'ListItem', 'position': position, 'name': row['name'], 'url': URL + '#' + row['source_id']}
            for position, row in enumerate(ordered, 1)
        ],
    }
    social = (f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(TITLE)}">'
              f'<meta property="og:description" content="{esc(DESCRIPTION)}"><meta property="og:url" content="{URL}">')
    markup = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    page = g.page(TITLE, DESCRIPTION, body, URL)
    page = page.replace('</head>', social + '<script type="application/ld+json">' + markup + '</script></head>', 1)
    destination = root / STATE_PATH / 'index.html'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(wrap_html(page), encoding='utf-8')
    print(f'DE_STATE_GUIDE_OK physical={len(physical)} visiting={len(mobile) + len(network)} chemotherapy={len(chemo)}')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
