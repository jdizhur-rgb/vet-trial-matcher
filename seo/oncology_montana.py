"""Render the Montana veterinary oncology care guide from the directory."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = 'veterinary-oncology/montana'
URL = f'{g.SITE}/{STATE_PATH}/'
TITLE = 'Veterinary oncology and cancer care in Montana'
DESCRIPTION = (
    'Find veterinary oncology, chemotherapy, radiation therapy and tumor surgery for dogs and cats '
    'in Montana, with clinic contacts and referral information.'
)


def generate(root, catalog_path=None):
    source = Path(catalog_path) if catalog_path else ROOT / 'data/oncology_centers.json'
    rows = sorted(
        (row for row in json.loads(source.read_text(encoding='utf-8'))['centers']
         if row['country'] == 'USA' and row['region'] == 'MT'),
        key=lambda row: (row.get('city') or '', row['name']),
    )
    assert rows and len({row['source_id'] for row in rows}) == len(rows)
    local = [row for row in rows if row.get('location_type', 'physical') == 'physical']
    mobile = [row for row in rows if row.get('location_type') == 'mobile']
    specialist = [row for row in local if 'Medical oncology' in row['services']]
    chemotherapy = [row for row in local if 'Chemotherapy' in row['services']]
    local_chemotherapy = [row for row in chemotherapy if row not in specialist]
    other = [row for row in local if row not in specialist and row not in chemotherapy]

    sections, links, ordered = [], [], []
    for anchor, heading, records in (
        ('oncology', 'Dedicated oncology', specialist),
        ('chemotherapy', 'Local chemotherapy', local_chemotherapy),
        ('local-care', 'Tumor surgery and local cancer care', other),
        ('mobile-care', 'Mobile surgery', mobile),
    ):
        if records:
            ordered.extend(records)
            links.append(f'<a href="#{anchor}">{heading}</a>')
            sections.append(
                f'<section id="{anchor}"><h2>{heading}</h2><div class="ri-listings">'
                + ''.join(listing(row) for row in records) + '</div></section>'
            )
    assert len(ordered) == len(rows)
    mobile_summary = f' · {len(mobile)} mobile service' if mobile else ''
    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / Montana</p>
<h1>{TITLE}</h1>
<p class="lead">Find cancer care for dogs and cats in Montana, including dedicated oncology in Bozeman and Missoula, chemotherapy in several parts of the state and clinics that list tumor surgery.</p>
<div class="ri-summary"><p><strong>{len(local)} clinic locations</strong> · {len(chemotherapy)} list chemotherapy{mobile_summary}</p>
<nav aria-label="On this page">{''.join(links)}<a href="#travel">Radiation and travel</a></nav></div>
<section><h2>Where to start</h2>
<p>In Bozeman, Bridger Veterinary Specialists &amp; Emergency takes referrals for medical and radiation oncology. The hospital describes administering chemotherapy and radiation on site and lists medical oncologist Patrick Khalife and radiation oncologist Blaise Burke. In Missoula, Sentinel Veterinary Specialists &amp; Emergency lists medical oncologist Melanie McMahon and describes administering chemotherapy. Oncology visits are by appointment. Ask each hospital who is seeing new cases and which steps can be done locally. <a href="https://www.bridgervetspecialists.com/services/oncology.html">Bridger oncology</a> · <a href="https://www.sentinelvse.com/services/oncology.html">Sentinel oncology</a> · <a href="https://www.sentinelvse.com/staff/">Sentinel team</a></p>
<p>Best Friends has separate practices in Billings and Great Falls, and each lists on-site injections and take-home oral chemotherapy. Mission Valley Veterinary Clinic in Ronan and Animal Clinic of Kalispell also list chemotherapy. In Helena, veterinary internist Britt Culver's practice publishes a range of cancer services, including chemotherapy and endoscopic tumor removal. Ask which treatments the clinic gives, who reviews bloodwork and how it works with your primary veterinarian or referral team. <a href="https://bfah.net/services/pet-chemotherapy">Best Friends in Billings</a> · <a href="https://bestfriendsvets.com/services/pet-chemotherapy">Best Friends in Great Falls</a> · <a href="https://www.missionvalleyvetclinicmt.com/services.pml">Mission Valley</a> · <a href="https://kalispellvet.com/pet-chemotherapy-kalispell-mt/">Animal Clinic of Kalispell</a> · <a href="https://montanavetspecialists.com/advance/">Montana Veterinary Specialists</a></p>
<p>The dental practices listed in Bozeman and Missoula focus on oral tumors and other dental or jaw procedures. For any operation, ask who will perform it, whether the clinic can offer the type of surgery recommended, and how samples will be sent for pathology. I Kare lists mass removal through its mobile practice in the Bitterroot Valley and surrounding communities. Ask where surgery would take place for your pet. <a href="https://montanapetdentist.com/services/oral-tumors/">Bozeman oral tumor care</a> · <a href="https://missoulavetdentist.com/oral-cancer-care/">Missoula oral tumor care</a> · <a href="https://ikareveterinaryservice.com/">I Kare services</a></p>
</section>
{''.join(sections)}
<section id="travel"><h2>Radiation and travel</h2>
<p>Bridger in Bozeman describes treating patients with radiation. Sentinel's Missoula oncology page includes radiation and electrochemotherapy among the treatment options it discusses. Ask where a recommended procedure takes place before making travel plans. The public sources reviewed did not establish current local electrochemotherapy appointments. <a href="https://www.bridgervetspecialists.com/services/oncology.html">Bridger oncology</a> · <a href="https://www.sentinelvse.com/services/oncology.html">Sentinel oncology</a></p>
<p>Washington State University in Pullman, Washington, and Colorado State University's Flint Animal Cancer Center in Fort Collins, Colorado, publish on-site veterinary radiation services. If you are comparing out-of-state options, ask the receiving team whether it will review records before a visit, how many appointments the proposed plan requires and what follow-up your local clinic can handle. <a href="https://hospital.vetmed.wsu.edu/small-animal/cats-and-dogs/oncology/">Washington State oncology</a> · <a href="https://www.csuanimalcancercenter.org/our-services/">Flint Animal Cancer Center services</a></p>
<p>Use the <a href="/matcher/centers/">oncology care finder</a> to compare clinics by location and service. Use the <a href="/matcher/">clinical trial finder</a> to look for treatment studies by diagnosis.</p>
</section>
<p class="ri-notice">We reviewed public practice, professional association and other directory sources on December 12, 2026. Clinic cards show their own review dates. Confirm the clinician, service, costs and current availability directly with the clinic.</p>
</div>'''
    schema = {
        '@context': 'https://schema.org', '@type': 'ItemList', 'name': TITLE, 'numberOfItems': len(ordered),
        'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': row['name'], 'url': f"{URL}#{row['source_id']}"}
            for i, row in enumerate(ordered, 1)
        ],
    }
    social = (
        f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(TITLE)}">'
        f'<meta property="og:description" content="{esc(DESCRIPTION)}"><meta property="og:url" content="{URL}">'
    )
    markup = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    page = g.page(TITLE, DESCRIPTION, body, URL)
    page = page.replace('</head>', social + '<script type="application/ld+json">' + markup + '</script></head>', 1)
    destination = root / STATE_PATH / 'index.html'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(wrap_html(page), encoding='utf-8')
    print(f'MT_STATE_GUIDE_OK physical={len(local)} mobile={len(mobile)} chemotherapy={len(chemotherapy)}')


if __name__ == '__main__':
    generate(ROOT / 'seo/site')
