#!/usr/bin/env python3
"""Minnesota veterinary cancer care guide from the canonical care directory."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_massachusetts import service_listing
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = 'veterinary-oncology/minnesota'
URL = 'https://vettrialfinder.com/' + STATE_PATH + '/'
TITLE = 'Veterinary oncology and cancer care in Minnesota'
DESCRIPTION = ('Find veterinary oncologists, chemotherapy, radiation therapy, electrochemotherapy '
               'and local tumor surgery for dogs and cats in Minnesota.')


def state_rows():
    rows = json.loads((ROOT / 'data/oncology_centers.json').read_text(encoding='utf-8'))['centers']
    return sorted(
        (row for row in rows if row['country'] == 'USA' and row['region'] == 'MN'),
        key=lambda row: (row['city'], row['name']),
    )


def generate(root):
    rows = state_rows()
    assert rows and all(row['source_id'] and row['website'] and row['last_verified'] for row in rows)
    physical = [row for row in rows if row.get('location_type', 'physical') == 'physical']
    mobile = [row for row in rows if row.get('location_type') == 'mobile']
    assert len(physical) + len(mobile) == len(rows)
    oncology = [row for row in physical if 'Medical oncology' in row['services']]
    chemo = [row for row in physical if 'Chemotherapy' in row['services']]
    local_chemo = [row for row in chemo if row not in oncology]
    local = [row for row in physical if row not in oncology and row not in local_chemo]
    groups = [
        ('specialty-care', 'Dedicated veterinary oncology', oncology, listing),
        ('local-chemotherapy', 'Local chemotherapy', local_chemo, listing),
        ('local-care', 'Local cancer care and tumor surgery', local, listing),
        ('visiting-care', 'Mobile and visiting surgery services', mobile, service_listing),
    ]

    sections, navigation, ordered = [], [], []
    for anchor, heading, records, render in groups:
        if not records:
            continue
        navigation.append(f'<a href="#{anchor}">{heading}</a>')
        ordered.extend(records)
        cards = ''.join(render(row) for row in records)
        sections.append(f'<section id="{anchor}"><h2>{heading}</h2><div class="ri-listings">{cards}</div></section>')

    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / Minnesota</p>
<h1>{TITLE}</h1>
<p class="lead">Where to find a veterinary oncologist, chemotherapy, radiation therapy, electrochemotherapy or tumor removal for dogs and cats in Minnesota. Each listing shows the services documented for that location and how to contact the clinic.</p>
<div class="ri-summary"><p><strong>{len(physical)} clinic locations</strong> · {len(chemo)} list chemotherapy · {len(mobile)} mobile or visiting services</p>
<nav aria-label="On this page">{''.join(navigation)}<a href="#clinical-trials">Clinical trials</a></nav></div>
<section><h2>Radiation therapy and electrochemotherapy</h2>
<p>The University of Minnesota’s Lewis Small Animal Hospital in St. Paul provides medical oncology and radiation therapy. BluePearl in Arden Hills and the Animal Emergency &amp; Referral Center of Minnesota in Oakdale list electrochemotherapy (ECT). AERC coordinates radiation referrals with other facilities. <a href="https://vmc.umn.edu/services/medical-oncology-and-radiation-therapy">University of Minnesota oncology</a> · <a href="https://bluepearlvet.com/hospital/arden-hills-mn/specialties-services/oncology/">BluePearl Arden Hills oncology</a> · <a href="https://www.aercmn.com/veterinary-services/oncology.html">AERC Oakdale oncology</a></p></section>
{''.join(sections)}
<section id="clinical-trials"><h2>Clinical trials</h2>
<p>See the <a href="/centers/university-of-minnesota/">University of Minnesota research center</a> or use the <a href="/matcher/">clinical trial finder</a> to search by diagnosis. To compare clinics in neighboring states or look for the nearest options by ZIP code, use the <a href="/matcher/centers/">oncology care finder</a>.</p></section>
<div class="ri-notice"><p><strong>Directory coverage.</strong> The statewide search used public directories and clinic sources across Minnesota on October 27, 2026. Individual record dates appear in the cards. Some clinic services and intake details still need confirmation. Before booking, ask the clinic where treatment takes place, whether a referral is needed, and what the visit or procedure costs.</p></div></div>'''
    text = g.page(TITLE, DESCRIPTION, body, URL)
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
    text = text.replace('</head>', social + '<script type="application/ld+json">' + markup + '</script></head>', 1)
    destination = root / STATE_PATH / 'index.html'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(wrap_html(text), encoding='utf-8')
    print(f'MN_STATE_GUIDE_OK physical={len(physical)} mobile={len(mobile)} chemotherapy={len(chemo)}')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
