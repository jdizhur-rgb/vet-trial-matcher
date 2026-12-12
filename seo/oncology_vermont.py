#!/usr/bin/env python3
"""Render the Vermont veterinary cancer care guide from the directory."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_massachusetts import service_listing
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = 'veterinary-oncology/vermont'
URL = f'{g.SITE}/{STATE_PATH}/'
TITLE = 'Veterinary oncology and cancer care in Vermont'
DESCRIPTION = ('Find veterinary oncology, local chemotherapy and tumor surgery for dogs and cats '
               'in Vermont, with clinic contacts and regional radiation options.')


def state_rows():
    catalog = json.loads((ROOT / 'data/oncology_centers.json').read_text(encoding='utf-8'))
    return sorted(
        (row for row in catalog['centers'] if row['country'] == 'USA' and
         (row['region'] == 'VT' or (row.get('location_type') == 'mobile' and
                                  row.get('source_id') == 'nh-4-paws-mobile-vet-care'))),
        key=lambda row: (row.get('city', ''), row['name']),
    )


def generate(root):
    rows = state_rows()
    assert rows and len(rows) == len({row['source_id'] for row in rows})
    assert all(row['website'] and row['last_verified'] for row in rows)
    physical = [row for row in rows if row.get('location_type', 'physical') == 'physical']
    mobile = [row for row in rows if row.get('location_type') == 'mobile']
    restricted = [row for row in physical if row.get('accepting_new_patients') is False
                  or row.get('restricted_access')]
    oncology = [row for row in physical if 'Medical oncology' in row['services'] and row not in restricted]
    chemo = [row for row in physical if 'Chemotherapy' in row['services']]
    local_chemo = [row for row in chemo if row not in oncology and row not in restricted]
    local = [row for row in physical if row not in oncology and row not in local_chemo and row not in restricted]
    counts = [f'<strong>{len(physical)} clinic locations</strong>', f'{len(chemo)} list chemotherapy']
    if mobile:
        label = 'service' if len(mobile) == 1 else 'services'
        counts.append(f'{len(mobile)} mobile or visiting surgical {label}')
    groups = (
        ('oncology', 'Veterinary oncology', oncology, listing),
        ('chemotherapy', 'Local chemotherapy', local_chemo, listing),
        ('surgery', 'Local cancer care and tumor surgery', local, listing),
        ('visiting', 'Visiting surgery', mobile, service_listing),
        ('intake', 'Clinics with intake restrictions', restricted, listing),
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
    assert len(ordered) == len(rows)
    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> /
<a href="/veterinary-oncology/">Care guides</a> / Vermont</p>
<h1>{TITLE}</h1>
<p class="lead">Find an oncologist, local chemotherapy or tumor surgery for dogs and cats in Vermont. The listings show what each clinic publishes about its services and how to reach it.</p>
<div class="ri-summary"><p><strong>{' · '.join(counts)}</p>
<nav aria-label="On this page">{''.join(links)}<a href="#radiation">Radiation therapy and clinical trials</a></nav></div>
<section><h2>Where to start</h2>
<p>Peak Veterinary Referral Center in Williston lists board-certified oncologist Courtney Zwahlen and publishes a limited list of diagnoses it currently accepts for new oncology consultations. The list includes lymphoma, high-grade mast cell tumors, myeloma, histiocytic sarcoma, hemangiosarcoma, osteosarcoma and melanoma. If your pet has a different diagnosis, ask the hospital where it is referring new cases. <a href="https://www.peakveterinary.com/services/oncology">Peak oncology and intake</a></p>
<p>West Mountain Animal Hospital in Bennington lists injectable chemotherapy at the practice. Ask which protocols it can give and who would manage the treatment plan and bloodwork. <a href="https://www.wmah.net/services/oncology">West Mountain oncology</a></p>
<p>Burlington Emergency and Veterinary Specialists in Williston and Veterinary Surgery of Vermont in South Burlington list cancer surgery. Ascend Veterinary Surgery arranges visiting specialist procedures through your primary veterinarian. 4 Paws Mobile Vet Care offers mass removal and surgical biopsies in parts of the Upper Valley and eastern Vermont. <a href="https://bevsvt.com/pet-surgery-williston-vt/">BEVS surgery</a> · <a href="https://www.vetsurgeryvt.com/">Veterinary Surgery of Vermont</a> · <a href="https://ascendveterinarysurgery.com/services/surgical-procedures/">Ascend procedures</a> · <a href="https://www.4pawsmobilevet.com/services">4 Paws services</a></p>
</section>
{''.join(sections)}
<section><h2>Medical oncology outside Vermont</h2>
<p>If Peak cannot take the case, Upstate Veterinary Specialties in Latham, New York, and Integrity Veterinary Center in Northampton, Massachusetts, both list medical oncology. CENTREDMVET Montréal is another option for owners who can travel to Québec. Confirm appointment availability and travel requirements before booking. <a href="https://www.uvsonline.com/specialty/oncology/">Upstate oncology</a> · <a href="https://integrityvetcenter.com/services/oncology/">Integrity oncology</a> · <a href="https://centredmvet.com/en/specialite/oncology/">CENTREDMVET oncology</a></p>
</section>
<section id="radiation"><h2>Radiation therapy and clinical trials</h2>
<p>Peak mentions radiation in its oncology overview. Ask which hospital would deliver treatment before arranging a trip. Three regional centers that publish on-site treatment are Port City Veterinary Referral Hospital in Portsmouth, New Hampshire, Tufts Foster Hospital in North Grafton, Massachusetts, and Cornell University Hospital for Animals in Ithaca, New York. Ask about referral requirements and the number of visits the proposed treatment would take. <a href="https://www.portcityvet.com/services/radiation-oncology">Port City radiation oncology</a> · <a href="https://vet.tufts.edu/foster-hospital-small-animals/specialty-services/oncology">Tufts oncology</a> · <a href="https://www.vet.cornell.edu/hospitals/services/oncology">Cornell oncology</a></p>
<p>Use the <a href="/matcher/centers/">oncology care finder</a> to compare clinics by location and service or the <a href="/matcher/">clinical trial finder</a> to search for studies by diagnosis.</p>
</section>
<p class="ri-notice">Clinic cards retain the dates of their directory reviews. Confirm the procedure, who will provide it and whether the clinic can accept your pet’s case before booking.</p>
</div>'''

    schema = {
        '@context': 'https://schema.org', '@type': 'ItemList', 'name': TITLE,
        'numberOfItems': len(ordered),
        'itemListElement': [
            {'@type': 'ListItem', 'position': position, 'name': row['name'],
             'url': URL + '#' + row['source_id']}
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
    print(f'VT_STATE_GUIDE_OK physical={len(physical)} mobile={len(mobile)} chemotherapy={len(chemo)}')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
