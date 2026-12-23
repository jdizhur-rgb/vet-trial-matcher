#!/usr/bin/env python3
"""Publish the index of veterinary oncology care guides."""
from pathlib import Path

import generate_seo as g
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
INDEX_PATH = 'veterinary-oncology'
TITLE = 'Veterinary oncology care guides'
DESCRIPTION = ('Browse regional guides to cancer care for dogs and cats, including veterinary '
               'oncologists, specialty hospitals and local treatment options.')
STATES = (
    ('Alaska', 'alaska'),
    ('Arkansas', 'arkansas'),
    ('Connecticut', 'connecticut'),
    ('Delaware', 'delaware'),
    ('Hawaii', 'hawaii'),
    ('Idaho', 'idaho'),
    ('Iowa', 'iowa'),
    ('Kansas', 'kansas'),
    ('Louisiana', 'louisiana'),
    ('Maine', 'maine'),
    ('Massachusetts', 'massachusetts'),
    ('Minnesota', 'minnesota'),
    ('Mississippi', 'mississippi'),
    ('Montana', 'montana'),
    ('Nebraska', 'nebraska'),
    ('New Mexico', 'new-mexico'),
    ('North Dakota', 'north-dakota'),
    ('Oklahoma', 'oklahoma'),
    ('Rhode Island', 'rhode-island'),
    ('South Dakota', 'south-dakota'),
    ('Vermont', 'vermont'),
    ('West Virginia', 'west-virginia'),
    ('Wyoming', 'wyoming'),
)


def generate(root):
    state_links = '\n'.join(
        f'<li><a href="/{INDEX_PATH}/{slug}/">{name}</a></li>'
        for name, slug in STATES
    )
    body = f'''<div class="care-guide-index">
<style>
.care-guide-index .guide-list{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr));gap:.45rem 1.5rem;max-width:35rem;padding-inline-start:1.25rem}}
.care-guide-index .guide-list a{{display:inline-block;padding-block:.25rem}}
</style>
<h1>{TITLE}</h1>
<p>{DESCRIPTION}</p>
<p><a href="/matcher/centers/">Search clinics by location or service</a></p>
<section aria-labelledby="us-guides">
<h2 id="us-guides">United States</h2>
<ul class="guide-list">{state_links}</ul>
</section>
<section aria-labelledby="europe-guides">
<h2 id="europe-guides">Europe</h2>
<ul class="guide-list"><li><a href="/{INDEX_PATH}/germany/">Germany</a> · <a href="/{INDEX_PATH}/germany/de/" hreflang="de" lang="de">Deutschland (Deutsch)</a></li></ul>
</section>
</div>'''
    destination = root / INDEX_PATH / 'index.html'
    destination.parent.mkdir(parents=True, exist_ok=True)
    page = g.page(TITLE, DESCRIPTION, body, f'{g.SITE}/{INDEX_PATH}/')
    destination.write_text(wrap_html(page), encoding='utf-8')
    print('ONCOLOGY_GUIDE_INDEX_OK')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
