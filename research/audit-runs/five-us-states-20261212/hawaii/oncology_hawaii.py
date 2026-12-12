#!/usr/bin/env python3
"""Render the Hawaii veterinary cancer care guide from the care catalog."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = 'veterinary-oncology/hawaii'
URL = f'{g.SITE}/{STATE_PATH}/'
TITLE = 'Veterinary oncology and cancer care in Hawaii'
DESCRIPTION = ('Find veterinary oncologists, local chemotherapy and tumor surgery for dogs and cats '
               'on Oʻahu, Maui, Kauaʻi and Hawaiʻi Island.')

ISLANDS = (
    ('oahu', 'Oʻahu', {'Aiea', 'Honolulu', 'Kailua', 'Kaneohe', 'Pearl City', 'Waipahu', 'Kapolei', 'Mililani'}),
    ('maui', 'Maui', {'Kahului', 'Kihei', 'Kula', 'Makawao', 'Wailuku', 'Lahaina'}),
    ('kauai', 'Kauaʻi', {'Kalaheo', 'Kilauea', 'Lihue', 'Kapaa'}),
    ('hawaii-island', 'Hawaiʻi Island', {'Kailua-Kona', 'Kapaau', 'Keaau', 'Hilo', 'Kamuela', 'Waimea'}),
)


def mobile_listing(row):
    identity = esc(row['source_id'])
    service_area = esc(row['service_area'])
    note = esc(row['availability_note'])
    checked = esc(row['last_verified'])
    return f'''<article class="ri-listing" id="{identity}" data-source-id="{identity}">
<h3>{esc(row['name'])}</h3><p class="ri-address">{service_area}</p>
<ul class="ri-services" aria-label="Listed services"><li>Tumor surgery</li></ul><p>{note}</p>
<p class="ri-contacts"><a href="{esc(row['website'])}" target="_blank" rel="noopener">Official service website</a></p>
<p class="ri-source-date">Directory record checked: <time datetime="{checked}">{checked}</time></p></article>'''


def generate(root):
    catalog = json.loads((ROOT / 'data/oncology_centers.json').read_text(encoding='utf-8'))
    rows = sorted((r for r in catalog['centers'] if r['country'] == 'USA' and r['region'] == 'HI'),
                  key=lambda row: (row.get('city', ''), row['name']))
    assert rows and len(rows) == len({row['source_id'] for row in rows})
    physical = [r for r in rows if r.get('location_type', 'physical') == 'physical']
    mobile = [r for r in rows if r.get('location_type') == 'mobile']
    specialist = [r for r in physical if 'Medical oncology' in r['services']]
    local = [r for r in physical if r not in specialist]
    chemotherapy = [r for r in physical if 'Chemotherapy' in r['services']]
    sections, links, ordered = [], [], []

    def section(anchor, heading, records, render=listing):
        if records:
            ordered.extend(records)
            links.append(f'<a href="#{anchor}">{heading}</a>')
            cards = ''.join(render(row) for row in records)
            sections.append(f'<section id="{anchor}"><h2>{heading}</h2><div class="ri-listings">{cards}</div></section>')

    section('specialists', 'Medical oncology referral hospitals', specialist)
    for anchor, island, cities in ISLANDS:
        section(anchor, f'Local cancer care on {island}', [r for r in local if r['city'] in cities])
    section('other-clinics', 'Additional clinics', [r for r in local if r not in ordered])
    section('visiting-surgery', 'Visiting surgery', mobile, mobile_listing)
    assert len(ordered) == len(rows)

    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / Hawaii</p>
<h1>{TITLE}</h1>
<p class="lead">Hawaii’s two dedicated medical oncology hospitals in this guide are on Oʻahu. Clinics on Maui and Hawaiʻi Island also list chemotherapy, and several on Kauaʻi offer tumor removal. Ask what can be done close to home and which visits would require travel.</p>
<div class="ri-summary"><p><strong>{len(physical)} clinic locations</strong> · {len(chemotherapy)} list chemotherapy · {len(mobile)} visiting surgery service</p>
<nav aria-label="On this page">{''.join(links)}<a href="#radiation">Radiation and travel</a></nav></div>
<section><h2>Where to start</h2>
<p>In Honolulu, Veterinary Emergency + Referral Center of Hawaii lists medical oncology with Kaitlin Esson, DACVIM (Oncology), and surgical oncology with Kathryn Pitt, DACVS-SA and Fellow, Surgical Oncology. Ask your veterinarian to send the referral and records, then call VERC for a specialty appointment. In Pearl City, VCA Family and Oahu Veterinary Specialty Center lists medical oncologist Lucy Teddy, DACVIM (Oncology), and describes giving chemotherapy at the hospital. <a href="https://www.verchawaii.com/services/oncology">VERC oncology</a> · <a href="https://www.verchawaii.com/our-referral-process">VERC referral process</a> · <a href="https://vcahospitals.com/family/specialty/departments/oncology/chemotherapy">VCA Pearl City chemotherapy</a></p>
<p>On Maui, At Home Animal Hospital in Kahului, Animal Care and Wellness Center in Kula, and Makawao Veterinary Clinic list chemotherapy. On Hawaiʻi Island, Keauhou Veterinary Hospital in Kailua-Kona lists chemotherapy. Ask which drugs the local team can give and whether it can work with the oncologist overseeing your pet’s case. <a href="https://mauivet.com/services/pet-chemotherapy">At Home Animal Hospital</a> · <a href="https://warmvet.com/services/pet-chemotherapy">Animal Care and Wellness Center</a> · <a href="https://makawaovet.com/chemotherapy-cancer-care/">Makawao Veterinary Clinic</a> · <a href="https://keauhouvet.com/comprehensive-care/oncology/">Keauhou Veterinary Hospital</a></p>
<p>Sunrise Veterinary Surgical Services travels to referring clinics on Kauaʻi, Maui and Hawaiʻi Island for selected operations, including some extensive mass removals. Your local veterinarian assesses the case and contacts the surgeon. On Molokaʻi or Lānaʻi, ask your local veterinarian what can be done on island and where to send records if your pet needs a referral. <a href="https://www.sunrisevetsurg.com/">Sunrise Veterinary Surgical Services</a> · <a href="https://www.molokaihumanesociety.org/services/">Molokai Humane Society</a> · <a href="https://lanaiveterinarycare.com/">Lānaʻi Veterinary Care</a></p>
</section>
{''.join(sections)}
<section id="radiation"><h2>Radiation and travel</h2>
<p>VCA Pearl City publishes a radiation oncology page. Confirm whether the machine is currently in use there, who would deliver the treatment and where your pet’s appointments would take place. The public sources reviewed left current on-island external-beam radiation and electrochemotherapy unconfirmed. <a href="https://vcahospitals.com/family/specialty/departments/oncology/radiation-oncology-services-overview">VCA Pearl City radiation page</a></p>
<p>UC Davis publishes radiation services in California and has treated a dog referred from Hawaiʻi. If your veterinarian recommends a mainland consultation, ask the receiving clinic to review your pet’s records before you book flights. Check how many visits are expected, which follow-up can happen at home and the rules for bringing your pet back to Hawaiʻi. <a href="https://www.vetmed.ucdavis.edu/hospital/small-animal/oncology">UC Davis oncology</a> · <a href="https://dab.hawaii.gov/ai/aqs/aqs-info/">Hawaiʻi animal quarantine</a></p>
<p>Use the <a href="/matcher/centers/">oncology care finder</a> to compare clinics or the <a href="/matcher/">clinical trial finder</a> to search by diagnosis.</p></section>
<p class="ri-notice">Public sources reviewed December 12, 2026. Clinic cards show their own review dates. Confirm the treating veterinarian, services, costs and appointment with the clinic.</p>
</div>'''

    schema = {
        '@context': 'https://schema.org', '@type': 'ItemList', 'name': TITLE,
        'numberOfItems': len(ordered),
        'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': row['name'], 'url': URL + '#' + row['source_id']}
            for i, row in enumerate(ordered, 1)
        ],
    }
    meta = (f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(TITLE)}">'
            f'<meta property="og:description" content="{esc(DESCRIPTION)}"><meta property="og:url" content="{URL}">')
    schema_markup = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    page = g.page(TITLE, DESCRIPTION, body, URL)
    page = page.replace('</head>', meta + '<script type="application/ld+json">' + schema_markup + '</script></head>', 1)
    destination = root / STATE_PATH / 'index.html'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(wrap_html(page), encoding='utf-8')
    print(f'HI_STATE_GUIDE_OK physical={len(physical)} mobile={len(mobile)} chemotherapy={len(chemotherapy)}')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
