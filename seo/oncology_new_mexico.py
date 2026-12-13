#!/usr/bin/env python3
"""Render the New Mexico veterinary cancer care guide from catalog records."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = "veterinary-oncology/new-mexico"
URL = f"{g.SITE}/{STATE_PATH}/"
TITLE = "Veterinary oncology and cancer care in New Mexico"
DESCRIPTION = ("Find veterinary oncologists, chemotherapy, electrochemotherapy and tumor surgery for dogs "
               "and cats in New Mexico, plus radiation referrals and help with costs.")


def generate(root, *, rows=None):
    if rows is None:
        catalog = json.loads((ROOT / "data/oncology_centers.json").read_text(encoding="utf-8"))
        rows = catalog["centers"]
    records = sorted(
        (row for row in rows if row["country"] == "USA" and row["region"] == "NM"),
        key=lambda row: (row.get("city") or "", row["name"]),
    )
    assert records and len(records) == len({row["source_id"] for row in records})
    physical = [row for row in records if row.get("location_type", "physical") == "physical"]
    mobile = [row for row in records if row.get("location_type") == "mobile"]
    specialist = [row for row in physical if "Medical oncology" in row["services"]]
    chemotherapy = [row for row in physical if "Chemotherapy" in row["services"]]
    local_chemotherapy = [row for row in chemotherapy if row not in specialist]
    local_care = [row for row in physical if row not in specialist and row not in chemotherapy]

    sections, navigation, ordered = [], [], []
    for anchor, heading, group in (
        ("specialist", "Board-certified medical oncology", specialist),
        ("chemotherapy", "Local clinics that list chemotherapy", local_chemotherapy),
        ("surgery", "Tumor surgery and other local cancer care", local_care),
        ("mobile-care", "Mobile surgery", mobile),
    ):
        if group:
            ordered.extend(group)
            navigation.append(f'<a href="#{anchor}">{heading}</a>')
            cards = "".join(listing(row) for row in group)
            sections.append(
                f'<section id="{anchor}"><h2>{heading}</h2><div class="ri-listings">{cards}</div></section>'
            )
    assert len(ordered) == len(records)

    mobile_summary = f" · {len(mobile)} mobile service" if mobile else ""
    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / New Mexico</p>
<h1>{TITLE}</h1>
<p class="lead">New Mexico has board-certified veterinary oncologists in Albuquerque and Santa Fe, chemotherapy in Belen and tumor surgery in several smaller communities. Use the clinic listings to see what each location offers for dogs and cats.</p>
<div class="ri-summary"><p><strong>{len(physical)} clinic locations</strong> · {len(chemotherapy)} list chemotherapy{mobile_summary}</p>
<nav aria-label="On this page">{"".join(navigation)}<a href="#radiation">Radiation and travel</a><a href="#costs">Help with costs</a></nav></div>
<section><h2>Where to start</h2>
<p>VCA Veterinary Care Animal Hospital and Referral Center lists three board-certified medical oncologists at its Holly Avenue location in Albuquerque. The oncology team lists chemotherapy and a melanoma vaccine, and the hospital lists radiation oncology and specialty surgery. The manufacturer lists this hospital as an authorized ELIAS Cancer Immunotherapy center. Ask the oncology team about current intake, where each treatment step takes place and which radiation technique is available. <a href="https://vcahospitals.com/veterinary-care/specialty/departments/oncology">VCA Albuquerque oncology</a> · <a href="https://vcahospitals.com/veterinary-care/specialty/departments/oncology/radiation-treatment">VCA radiation treatment</a> · <a href="https://eliasanimalhealth.com/available-locations/">ELIAS authorized centers</a></p>
<p>In Santa Fe, Veterinary Cancer Care lists chemotherapy, electrochemotherapy and the ONCEPT melanoma vaccine. Board-certified veterinary oncologist Jeannette Kelly sees patients in person for the first visit. Owners can book directly, and the practice can coordinate follow-up with a local veterinarian afterward. When radiation is needed, the practice refers it elsewhere. <a href="https://vetcancercare.com/services/">Santa Fe oncology services</a> · <a href="https://vetcancercare.com/faq/">Booking and follow-up</a></p>
<p>Yucca Veterinary Medical Center in Belen lists chemotherapy and soft-tissue tumor removal. Gruda Veterinary Hospital in Santa Fe lists cancer work-up and tumor surgery and consults Colorado State University oncologists on protocols it performs in-house. Ask each clinic which drugs it currently gives and who will oversee treatment. <a href="https://yuccavet.com/veterinary-oncology-belen-nm/">Yucca oncology</a> · <a href="https://yuccavet.com/veterinary-surgery-belen-nm/">Yucca surgery</a> · <a href="https://grudavet.com/oncology/">Gruda oncology</a></p>
<p>For surgery outside the two oncology hubs, this guide lists clinics in Angel Fire, Edgewood, Farmington, Gallup, Las Cruces, Los Lunas, Raton, Ruidoso and Taos. Ask the surgeon how the clinic handles pathology and whether a specialist should see your pet before the operation. In Albuquerque, Veterinary Dentistry and Oral Surgery of New Mexico is a referral practice that lists oral tumor biopsy and removal. <a href="https://vetdentistrynm.com/oral-surgery/">Oral tumor surgery</a></p>
</section>
{"".join(sections)}
<section id="radiation"><h2>Radiation therapy and travel</h2>
<p>If the proposed radiation treatment requires travel, Colorado State University's Flint Animal Cancer Center in Fort Collins and Arizona Veterinary Oncology in Gilbert publish on-site radiation services. Sun City Veterinary Surgery Center in El Paso publishes its referral surgery options for tumors. Before you leave, ask whether the team can review your pet's records in advance, how many visits the treatment would take and which follow-up appointments your regular veterinarian can handle. <a href="https://www.csuanimalcancercenter.org/our-services/">Colorado State oncology</a> · <a href="https://www.arizonaveterinaryoncology.com/treatments/radiation">Gilbert radiation</a> · <a href="https://scvsc915.com/surgery">El Paso surgery</a></p>
</section>
<section id="costs"><h2>Help with veterinary cancer costs</h2>
<p>The Santa Fe Community Foundation's Athena Fund accepts applications from eligible low-income New Mexico residents for veterinary cancer-related expenses. Grants are capped at $1,000 over the pet's lifetime and depend on available funds. The treating clinic completes part of the application. <a href="https://www.santafecf.org/funds/vet-care">Athena Fund eligibility and application</a></p>
<p>Use the <a href="/matcher/centers/">oncology care finder</a> to compare clinics or the <a href="/matcher/">clinical trial finder</a> to search for studies by diagnosis.</p>
</section>
<p class="ri-notice">Reviewed December 12, 2026. The guide draws on public clinic, professional association and directory sources. Before booking, confirm the clinician, treatment, costs and availability with the clinic.</p>
</div>'''

    schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": TITLE,
        "numberOfItems": len(ordered),
        "itemListElement": [
            {"@type": "ListItem", "position": position, "name": row["name"], "url": URL + "#" + row["source_id"]}
            for position, row in enumerate(ordered, 1)
        ],
    }
    social = (f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(TITLE)}">'
              f'<meta property="og:description" content="{esc(DESCRIPTION)}"><meta property="og:url" content="{URL}">')
    markup = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")
    page = g.page(TITLE, DESCRIPTION, body, URL)
    page = page.replace("</head>", social + '<script type="application/ld+json">' + markup + "</script></head>", 1)
    destination = root / STATE_PATH / "index.html"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(wrap_html(page), encoding="utf-8")
    return destination


if __name__ == "__main__":
    generate(ROOT / "seo/site")
