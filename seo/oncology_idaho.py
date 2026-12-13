#!/usr/bin/env python3
"""Render the Idaho veterinary cancer care guide from catalog records."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = 'veterinary-oncology/idaho'
URL = f'{g.SITE}/{STATE_PATH}/'
TITLE = 'Veterinary oncology and cancer care in Idaho'
DESCRIPTION = ('Find veterinary oncology, local chemotherapy and tumor surgery for dogs and cats in Idaho, '
               'with clinic contacts and options for radiation across state lines.')

def generate(root):
    catalog = json.loads((ROOT / 'data/oncology_centers.json').read_text(encoding='utf-8'))
    rows = sorted(
        (row for row in catalog['centers'] if row['country'] == 'USA' and row['region'] == 'ID'
         and row.get('location_type', 'physical') == 'physical'),
        key=lambda row: (row.get('city', ''), row['name']),
    )
    assert rows and len(rows) == len({row['source_id'] for row in rows})
    specialists = [row for row in rows if 'Medical oncology' in row['services']]
    chemotherapy = [row for row in rows if 'Chemotherapy' in row['services']]
    clinics_with_chemotherapy = [row for row in chemotherapy if row not in specialists]
    local_care = [row for row in rows if row not in specialists and row not in chemotherapy]
    sections, links, ordered = [], [], []
    for anchor, title, records in (
        ('oncology', 'Veterinary medical oncology', specialists),
        ('chemotherapy', 'Clinics that list chemotherapy', clinics_with_chemotherapy),
        ('local-care', 'Tumor surgery and local cancer care', local_care),
    ):
        if records:
            ordered.extend(records)
            links.append(f'<a href="#{anchor}">{title}</a>')
            cards = ''.join(listing(row) for row in records)
            sections.append(f'<section id="{anchor}"><h2>{title}</h2><div class="ri-listings">{cards}</div></section>')
    assert len(ordered) == len(rows)

    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / Idaho</p>
<h1>{TITLE}</h1>
<p class="lead">Find veterinary oncologists, chemotherapy and tumor surgery for dogs and cats in Idaho. Compare treatment options near home and find hospitals that offer radiation across state lines.</p>
<div class="ri-summary"><p><strong>{len(rows)} clinic locations</strong> · {len(chemotherapy)} list chemotherapy</p>
<nav aria-label="On this page">{''.join(links)}<a href="#special-treatments">Immunotherapy and electrochemotherapy</a><a href="#radiation">Radiation therapy and travel</a></nav></div>
<section><h2>Where to start</h2>
<p>WestVet Boise in Garden City lists two board-certified veterinary medical oncologists, Carrie Hume and Kristine Walters. Ask the Garden City hospital which records to send, whether you need a referral and which clinician would see your pet. <a href="https://www.medvet.com/location/westvet-boise/">WestVet Boise</a> · <a href="https://www.medvet.com/refer-a-patient/">Referral information</a></p>
<p>If you are looking for chemotherapy closer to home, Northwest Animal Hospital in Boise lists chemotherapy and cancer surgery. In Post Falls, Inland Northwest Veterinary Specialty Care lists chemotherapy through its internal medicine practice, and VCA Kootenai lists chemotherapy at that branch. Countryside Veterinary Hospital in Idaho Falls describes giving chemotherapy for lymphoma and selected cancers. Ask the clinic which regimens it can give locally, who reviews bloodwork and whether it can take your pet's case. <a href="https://www.northwestanimal.com/advanced-healthcare">Northwest Animal Hospital</a> · <a href="https://inlandnwveterinaryspecialtycare.com/services/">Inland Northwest Veterinary Specialty Care</a> · <a href="https://vcahospitals.com/kootenai/services/advanced-care/chemotherapy">VCA Kootenai</a> · <a href="https://www.cvhvets.com/idaho-falls-id/cancer-treatment/">Countryside Veterinary Hospital</a></p>
<p>There are local options for mass removal in places including Sandpoint, Lewiston, Cascade, Bellevue, Twin Falls, Rigby and Victor. In Coeur d'Alene, Inland Northwest Veterinary Dentistry and Oral Surgery lists advanced jaw surgery for oral tumors. The public clinics at Idaho Humane Society in Boise and Mountain Humane in Hailey also list mass removal. Before booking, ask whether the team can handle the location of your pet's mass, how it handles pathology and what the procedure would cost. <a href="https://veterinarydentistidaho.com/oral-surgery/">Inland Northwest Veterinary Dentistry and Oral Surgery</a> · <a href="https://idahohumanesociety.org/veterinary/hospital-price-list/">Idaho Humane Society</a> · <a href="https://mountainhumane.org/veterinary-services/">Mountain Humane</a></p>
</section>
{''.join(sections)}
<section id="special-treatments"><h2>Immunotherapy and electrochemotherapy</h2>
<p>ELIAS Animal Health lists Doc Holly Pet Vet in Hayden as an authorized center for its canine cancer immunotherapy. Ask the clinic or program whether it currently accepts cases and where each part of treatment takes place. The sponsor and the clinic publish different numbers. <a href="https://eliasanimalhealth.com/available-locations/">ELIAS authorized centers</a> · <a href="https://dochollypetvet.com/contact/">Doc Holly Pet Vet</a></p>
<p>The reviewed Idaho clinic sources did not establish a location currently delivering electrochemotherapy (ECT). Veterinary Referral Center of Central Oregon in Bend lists ECT. Ask its oncology team whether it can review your pet's records before you travel. <a href="https://vrcvet.com/veterinary-oncology/">Veterinary Referral Center of Central Oregon</a></p>
</section>
<section id="radiation"><h2>Radiation therapy and travel</h2>
<p>The reviewed sources did not establish an Idaho location currently delivering external-beam veterinary radiation. Washington State University in Pullman and MedVet Salt Lake City publish radiation services. Ask the hospital whether it can review records before you travel, how many visits the proposed plan would require and what follow-up your local veterinarian could handle. <a href="https://hospital.vetmed.wsu.edu/small-animal/cats-and-dogs/oncology/">Washington State University oncology</a> · <a href="https://www.medvet.com/location/salt-lake-city/">MedVet Salt Lake City</a></p>
<p>Use the <a href="/matcher/centers/">oncology care finder</a> to compare locations in other states or the <a href="/matcher/">clinical trial finder</a> to search by diagnosis.</p>
</section>
<p class="ri-notice">This guide draws on public clinic, professional association and directory sources reviewed on December 12, 2026. Clinic cards show their review dates. Confirm the clinician, treatment, costs and availability directly with the clinic.</p>
</div>'''

    schema = {
        '@context': 'https://schema.org',
        '@type': 'ItemList',
        'name': TITLE,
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
    print(f'ID_STATE_GUIDE_OK physical={len(rows)} chemotherapy={len(chemotherapy)}')

if __name__ == '__main__':
    generate(ROOT / 'seo/site')
