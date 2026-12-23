#!/usr/bin/env python3
"""Publish reviewed state care guides in the shared site shell."""
from __future__ import annotations

import json
import re
from pathlib import Path

import generate_seo as g
from oncology_state_pages import GUIDE_CSS, esc
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
GUIDES = (
    ('AR', 'Arkansas', 'arkansas', 'Find veterinary oncology, local chemotherapy and tumor surgery for dogs and cats in Arkansas.'),
    ('IA', 'Iowa', 'iowa', 'Find veterinary oncology, chemotherapy, radiation therapy and tumor surgery for dogs and cats in Iowa.'),
    ('KS', 'Kansas', 'kansas', 'Find veterinary oncology, chemotherapy, radiation therapy and tumor surgery for dogs and cats in Kansas.'),
    ('LA', 'Louisiana', 'louisiana', 'Find veterinary oncology, chemotherapy, radiation therapy and tumor surgery for dogs and cats in Louisiana.'),
    ('NE', 'Nebraska', 'nebraska', 'Find veterinary oncology, local chemotherapy and tumor surgery for dogs and cats in Nebraska.'),
    ('OK', 'Oklahoma', 'oklahoma', 'Find veterinary oncology, chemotherapy, tumor surgery and out-of-state radiation options for dogs and cats in Oklahoma.'),
)

TABLE_CSS = '''
.ri-care-guide .guide-table{overflow-x:auto;margin:20px 0}
.ri-care-guide .guide-table table{border-collapse:collapse;width:100%;min-width:38rem}
.ri-care-guide .guide-table th,.ri-care-guide .guide-table td{border-bottom:1px solid #d9e2ea;padding:10px 12px;text-align:left;vertical-align:top}
.ri-care-guide .guide-table th{background:#edf4f8;color:#315f7d}
.ri-care-guide .guide-table td:nth-child(3){white-space:nowrap}
'''


def generate(output):
    catalog = json.loads((ROOT / 'data/oncology_centers.json').read_text(encoding='utf-8'))
    for code, state, slug, description in GUIDES:
        route = f'veterinary-oncology/{slug}'
        url = f'{g.SITE}/{route}/'
        title = f'Veterinary oncology and cancer care in {state}'
        content = (ROOT / 'seo' / 'content' / f'oncology-care-{slug}.html').read_text(encoding='utf-8')
        records = {
            row['source_id']: row['name'] for row in catalog['centers']
            if row['country'] == 'USA' and row['region'] == code and row.get('source_id')
        }
        identities = re.findall(r'data-source-id="([^"]+)"', content)
        assert identities and len(identities) == len(set(identities))
        schema = {
            '@context': 'https://schema.org',
            '@type': 'ItemList',
            'name': title,
            'numberOfItems': len(identities),
            'itemListElement': [
                {'@type': 'ListItem', 'position': index, 'name': records[identity], 'url': f'{url}#{identity}'}
                for index, identity in enumerate(identities, 1)
            ],
        }
        breadcrumbs = {
            '@context': 'https://schema.org',
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': position, 'name': name, 'item': link}
                for position, (name, link) in enumerate((
                    ('Vet Cancer Care Finder', f'{g.SITE}/'),
                    ('Care guides', f'{g.SITE}/veterinary-oncology/'),
                    (state, url),
                ), 1)
            ],
        }
        body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}{TABLE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / {state}</p>
<h1>{title}</h1>
{content}</div>'''
        social = (f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}">'
                  f'<meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{url}">')
        markup = ''.join(
            '<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
            + '</script>'
            for data in (schema, breadcrumbs)
        )
        page = g.page(title, description, body, url)
        page = page.replace('</head>', social + markup + '</head>', 1)
        destination = output / route / 'index.html'
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(wrap_html(page), encoding='utf-8')
        print(f'ONCOLOGY_STATE_GUIDE_OK {code} clinics={len(identities)}')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
