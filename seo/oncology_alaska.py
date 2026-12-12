#!/usr/bin/env python3
"""Render the Alaska veterinary cancer care guide from catalog records."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = 'veterinary-oncology/alaska'
URL = f'{g.SITE}/{STATE_PATH}/'
TITLE = 'Veterinary oncology and cancer care in Alaska'
DESCRIPTION = ('Find local chemotherapy, tumor surgery and specialist-supported cancer care for dogs and cats '
               'in Alaska, with clinic contacts and radiation referrals.')


def generate(root):
    catalog = json.loads((ROOT / 'data/oncology_centers.json').read_text(encoding='utf-8'))
    rows = sorted(
        (row for row in catalog['centers'] if row['country'] == 'USA' and row['region'] == 'AK'),
        key=lambda row: (row.get('city', ''), row['name']),
    )
    assert rows and len(rows) == len({row['source_id'] for row in rows})
    specialist = [row for row in rows if 'Medical oncology' in row['services']]
    chemotherapy = [row for row in rows if 'Chemotherapy' in row['services']]
    local_chemo = [row for row in chemotherapy if row not in specialist]
    local_care = [row for row in rows if row not in specialist and row not in chemotherapy]
    sections, links, ordered = [], [], []
    for anchor, heading, records in (
        ('specialist', 'Oncology with specialist support', specialist),
        ('chemotherapy', 'Clinics that list chemotherapy', local_chemo),
        ('surgery', 'Tumor surgery and local cancer care', local_care),
    ):
        if records:
            ordered.extend(records)
            links.append(f'<a href="#{anchor}">{heading}</a>')
            cards = ''.join(listing(row) for row in records)
            sections.append(
                f'<section id="{anchor}"><h2>{heading}</h2><div class="ri-listings">{cards}</div></section>'
            )
    assert len(ordered) == len(rows)

    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / Alaska</p>
<h1>{TITLE}</h1>
<p class="lead">Find chemotherapy and tumor surgery for dogs and cats in Alaska. The guide also covers remote specialist support, treatments to ask about and radiation referrals across state lines.</p>
<div class="ri-summary"><p><strong>{len(rows)} clinic locations</strong> · {len(chemotherapy)} list chemotherapy</p>
<nav aria-label="On this page">{''.join(links)}<a href="#availability">Treatments to ask about</a><a href="#radiation">Radiation therapy and travel</a></nav></div>
<section><h2>Where to start</h2>
<p>At Tier 1 Veterinary Medical Center in Palmer, the Alaska team examines and treats pets locally and has a chemotherapy suite. Megan Breit, a board-certified veterinary oncologist, works with the local team by reviewing cases and helping plan treatment remotely. <a href="https://tier1vet.com/advanced-oncology-chemotherapy/">Tier 1 chemotherapy</a> · <a href="https://www.nwvetoncology.com/puget-sound-veterinary-specialty-emergency-gig-harbor-wa-1-1">How the remote consultation works</a></p>
<p>Aurora Animal Hospital in Fairbanks and Juneau Veterinary Hospital both describe giving chemotherapy and performing surgery for pets with cancer. At All Creatures in Wasilla, the practice identifies the veterinarian who provides chemotherapy. Pet’s Choice in Sitka and several VCA practices also list chemotherapy. Before traveling, ask which drugs the local team can give, who reviews bloodwork and whether the clinic can take your pet’s case. <a href="https://auroraanimal.com/pet-cancer-therapy-fairbanks-ak/">Aurora cancer care</a> · <a href="https://www.juneauvet.com/chemotherapy">Juneau chemotherapy</a> · <a href="https://allcreatures.bz/veterinarians/">All Creatures veterinarians</a> · <a href="https://www.petschoiceveterinaryhospital.com/chemotherapy.php">Pet’s Choice chemotherapy</a></p>
<p>In Palmer, Thrive Veterinary Surgical Services lists advanced tumor excision and reconstruction. In Southeast Alaska, Island to Island lists tumor removal through its full-service Ketchikan clinic. Confirm the proposed operation, where it will take place and how the clinic handles pathology. <a href="https://thriveveterinarysurgery.com/advanced-surgical-care/">Thrive surgical care</a> · <a href="https://islandtoislandvet.com/about-ketchican/">Island to Island in Ketchikan</a></p>
</section>
{''.join(sections)}
<section id="availability"><h2>Treatments to ask about</h2>
<p>Midnight Sun Animal Hospital in Anchorage advertises targeted electrochemotherapy through a visiting service. Ask the hospital whether the service currently takes referrals and when the treating team will be in Anchorage. ELIAS Animal Health lists Tier 1 in Palmer as an authorized treatment center. Ask Tier 1 whether it currently accepts cases for the program. <a href="https://midnightsunanimalhospital.com/internal-medicine">Midnight Sun electrochemotherapy</a> · <a href="https://eliasanimalhealth.com/available-locations/">ELIAS authorized centers</a></p>
</section>
<section id="radiation"><h2>Radiation therapy and travel</h2>
<p>The sources reviewed did not establish a site that currently delivers external-beam veterinary radiation in Alaska. PetCure Oncology in north Seattle and Washington State University in Pullman publish on-site radiation services in Washington. Ask the receiving team whether it can review the records before you travel, how many visits the proposed treatment would take and which follow-up visits your local veterinarian can handle. <a href="https://petcureoncology.com/locations/seattle/">PetCure Seattle</a> · <a href="https://hospital.vetmed.wsu.edu/small-animal/cats-and-dogs/oncology/">Washington State oncology</a></p>
<p>Use the <a href="/matcher/centers/">oncology care finder</a> to compare clinics or the <a href="/matcher/">clinical trial finder</a> to search for treatment studies by diagnosis.</p></section>
<p class="ri-notice">This guide draws on public clinic, professional association and directory sources reviewed on December 12, 2026. Clinic cards show their own review dates. Confirm the treatment, clinician, costs and availability directly with the clinic.</p>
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
    print(f'AK_STATE_GUIDE_OK physical={len(rows)} chemotherapy={len(chemotherapy)}')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
