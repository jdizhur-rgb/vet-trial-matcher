#!/usr/bin/env python3
"""Render the West Virginia veterinary cancer care guide."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_massachusetts import service_listing
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = 'veterinary-oncology/west-virginia'
URL = f'{g.SITE}/{STATE_PATH}/'
TITLE = 'Veterinary oncology and cancer care in West Virginia'
DESCRIPTION = ('Find local chemotherapy and tumor surgery for dogs and cats in West Virginia, '
               'with clinic contacts and regional referrals for specialist care and radiation.')


def generate(root):
    catalog = json.loads((ROOT / 'data/oncology_centers.json').read_text(encoding='utf-8'))
    rows = sorted(
        (row for row in catalog['centers'] if row['country'] == 'USA' and row['region'] == 'WV'),
        key=lambda row: (row.get('city', ''), row['name']),
    )
    assert rows and len(rows) == len({row['source_id'] for row in rows})
    assert all(row['website'] and row['last_verified'] for row in rows)
    physical = [row for row in rows if row.get('location_type', 'physical') == 'physical']
    visiting = [row for row in rows if row.get('location_type') in {'mobile', 'network'}]
    branch_to_confirm = [row for row in physical if row['source_id'] == 'parkersburg-veterinary-hospital']
    chemo = [row for row in physical if 'Chemotherapy' in row['services'] and row not in branch_to_confirm]
    surgery = [row for row in physical if row not in chemo and row not in branch_to_confirm]
    groups = (
        ('chemotherapy', 'Local chemotherapy', chemo, listing),
        ('check-location', 'Chemotherapy location to confirm', branch_to_confirm, listing),
        ('surgery', 'Local cancer care and tumor surgery', surgery, listing),
        ('surgical-network', 'Surgery network contact', visiting, service_listing),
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
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / West Virginia</p>
<h1>{TITLE}</h1>
<p class="lead">Find local chemotherapy and tumor surgery for dogs and cats in West Virginia, plus regional centers for specialist care and radiation.</p>
<div class="ri-summary"><p><strong>{len(physical)} clinic locations</strong> · {len(visiting)} surgical network contact · {len(chemo)} clinics list chemotherapy at their location · {len(branch_to_confirm)} practice lists chemotherapy with the treatment location to confirm</p>
<nav aria-label="On this page">{''.join(links)}<a href="#ask-about-chemotherapy">Other clinics to ask about chemotherapy</a><a href="#referrals">Regional referrals and radiation</a></nav></div>
<section><h2>Where to start</h2>
<p>Cross Lanes Veterinary Hospital and Pinnacle Pet Health in Morgantown both describe giving chemotherapy at their clinics. Pinnacle also lists tumor removal, organ resections and reconstructive surgery. When you call, ask who would manage the treatment, which drugs the clinic can give and whether it can work with a specialist if your pet needs one. <a href="https://crosslanesvet.com/pet-chemotherapy-cross-lanes-wv/">Cross Lanes chemotherapy</a> · <a href="https://pinnaclepethealth.com/morgantown-wv-pet-chemotherapy/">Pinnacle cancer care</a></p>
<p>Parkersburg Veterinary Hospital lists chemotherapy on the website shared by its Parkersburg and Vienna locations. Ask which office would give the treatment and which visits can be handled locally. <a href="https://www.parkersburgveterinaryhospital.net/services/oncology">Parkersburg Veterinary Hospital oncology</a></p>
<p>Several general practices list lump or tumor removal. Ask whether the clinic can take your pet’s particular case, where it sends samples for pathology and when it refers to a specialty surgeon.</p></section>
{''.join(sections)}
<section id="ask-about-chemotherapy"><h2>Other clinics to ask about chemotherapy</h2>
<p><strong>Greenbrier Veterinary Hospital, Lewisburg.</strong> The clinic’s parent company lists chemotherapy in a job posting for this location. The clinic’s patient-facing service pages give no details on chemotherapy. Call <a href="tel:3046451476">304-645-1476</a> to ask whether the Lewisburg team currently gives chemotherapy and which cases it accepts. <a href="https://www.greenbriervet.com/locations/lewisburg">Lewisburg clinic</a> · <a href="https://careers.nva.com/job/lewisburg/veterinarian/47909/81536907904">NVA job posting</a></p>
<p><strong>Hurricane Animal Hospital, Hurricane.</strong> The clinic describes working with veterinary oncologists and monitoring treatment in its cancer care section. Call <a href="tel:3047572287">304-757-2287</a> to ask whether chemotherapy can be given at the hospital and which visits require a referral. <a href="https://hurricaneanimalcare.com/treatments-services/">Hurricane cancer care and surgery</a></p></section>
<section id="referrals"><h2>Regional referrals and radiation</h2>
<p>For specialist care or radiation, compare Ohio State’s Veterinary Medical Center in Columbus, PetCure Oncology in Pittsburgh, Virginia Tech’s Animal Cancer Care and Research Center in Roanoke and The Oncology Service in Leesburg. Ask which site would deliver the recommended treatment, whether you need a referral and how many trips the plan would involve. <a href="https://vmc.vet.osu.edu/services/radiation-oncology">Ohio State radiation oncology</a> · <a href="https://petcureoncology.com/locations/pittsburgh-pennsylvania/">PetCure Pittsburgh</a> · <a href="https://cancercare.vetmed.vt.edu/oncology-services.html">Virginia Tech oncology</a> · <a href="https://tosvets.com/locations/oncology-service-leesburg">The Oncology Service Leesburg</a></p>
<p>Use the <a href="/matcher/centers/">oncology care finder</a> to compare clinics, or the <a href="/matcher/">clinical trial finder</a> to search for studies by diagnosis.</p></section>
<p class="ri-notice">This guide draws on the June 2026 state facility roster and public sources reviewed on December 12, 2026. Clinic cards show their directory review dates. Confirm the service, clinician, cost and current availability directly with the clinic.</p>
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
    print(f'WV_STATE_GUIDE_OK physical={len(physical)} network={len(visiting)} chemotherapy={len(chemo)}')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
