#!/usr/bin/env python3
"""Render the Mississippi veterinary cancer care guide from the catalog."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from oncology_state_pages import GUIDE_CSS, esc, listing
from site_shell import wrap_html

ROOT = Path(__file__).resolve().parents[1]
STATE_PATH = "veterinary-oncology/mississippi"
URL = f"{g.SITE}/{STATE_PATH}/"
TITLE = "Veterinary oncology and cancer care in Mississippi"
DESCRIPTION = ("Find veterinary cancer care for dogs and cats in Mississippi, including referral oncology, "
               "local chemotherapy, tumor surgery and radiation referrals.")
PARKWAY = "the-pet-hospital-parkway"


def generate(root):
    catalog = json.loads((ROOT / "data/oncology_centers.json").read_text(encoding="utf-8"))
    records = sorted(
        (row for row in catalog["centers"] if row["country"] == "USA" and row["region"] == "MS"),
        key=lambda row: (row.get("city") or "", row["name"]),
    )
    specialist = [row for row in records if "Medical oncology" in row["services"]]
    chemotherapy = [row for row in records if "Chemotherapy" in row["services"] and row["source_id"] != PARKWAY]
    local_chemotherapy = [row for row in chemotherapy if row not in specialist]
    remaining = [row for row in records if row not in specialist and row not in chemotherapy]
    surgery = [row for row in remaining if "Surgery" in row["services"] or "Surgical oncology" in row["services"]]
    other = [row for row in remaining if row not in surgery]

    groups, ordered = [], []
    for heading, rows in (
        ("Referral oncology", specialist),
        ("Local chemotherapy", local_chemotherapy),
        ("Tumor surgery", surgery),
        ("Other local cancer care", other),
    ):
        if rows:
            ordered.extend(rows)
            cards = "".join(
                listing(row, service_labels={"Chemotherapy": "Chemotherapy availability to confirm"})
                if row["source_id"] == PARKWAY else listing(row)
                for row in rows
            )
            groups.append(f'<h3>{heading}</h3><div class="ri-listings">{cards}</div>')
    assert records and len(ordered) == len(records) == len({row["source_id"] for row in records})

    body = f'''<div class="ri-care-guide"><style>{GUIDE_CSS}</style>
<p><a href="/matcher/centers/">Find oncology care</a> / <a href="/veterinary-oncology/">Care guides</a> / Mississippi</p>
<h1>{TITLE}</h1>
<p class="lead">Mississippi State University in Starkville provides referral oncology for dogs and cats. Several general practices in Mississippi give chemotherapy or perform selected operations to remove masses and tumors.</p>
<div class="ri-summary"><p><strong>{len(records)} clinic locations</strong> · {len(chemotherapy)} list chemotherapy</p>
<nav aria-label="On this page"><a href="#referral">Referral oncology</a><a href="#local-chemotherapy">Chemotherapy closer to home</a><a href="#radiation">Radiation and travel</a><a href="#clinics">Clinics by service</a></nav></div>
<section id="referral"><h2>Where to start for referral oncology</h2>
<p>The Mississippi State University Animal Health Center administers chemotherapy on site, usually as an outpatient treatment. It also lists surgery and immunotherapy for canine melanoma. Oncology appointments are by referral. Ask your veterinarian to send the records and call 662-325-1351 to confirm the appointment and treating clinician. <a href="https://www.vethospitals.msstate.edu/services/oncology">Mississippi State University oncology</a></p>
<p>Mississippi State’s Animal Emergency & Referral Center in Flowood has its own surgery referral line at 601-939-8999. The university’s small-animal surgery service includes oncologic procedures and gives separate scheduling numbers for Starkville and Flowood. Ask which hospital would perform the proposed operation. For chemotherapy through the university, contact the Starkville oncology service. <a href="https://www.vethospitals.msstate.edu/aerc">Flowood referral center</a> · <a href="https://www.vethospitals.msstate.edu/services/smallanimalsurgery">Mississippi State University surgery</a></p>
</section>
<section id="local-chemotherapy"><h2>Chemotherapy closer to home</h2>
<p>Dilworth Small Animal Hospital in Tupelo lists chemotherapy among the treatments it gives hospitalized patients. Gulf Coast Veterinary Hospital on Iberville Drive in Biloxi describes giving chemotherapy at the practice. Mannsdale Animal Clinic in Madison lists chemotherapy and refers patients elsewhere for radiation. Picayune Veterinary Clinic lists chemotherapy through its internal medicine service. When calling, ask which drug or regimen the clinic can provide, who will manage monitoring and when the practice can see your pet. <a href="https://www.dilworthsmallanimalhospital.com/Home.aspx">Dilworth</a> · <a href="https://www.gulfcoastveterinaryhospital.com/Services/Chemotherapy.aspx">Gulf Coast Veterinary Hospital</a> · <a href="https://www.themac.vet/services.html">Mannsdale</a> · <a href="https://www.picayuneveterinaryclinic.com/site/home">Picayune Veterinary Clinic</a></p>
<p>The Pet Hospital’s Parkway location in Hattiesburg describes cancer care and discusses chemotherapy among the available treatment approaches. Ask if the clinic can administer your pet’s prescribed regimen at Parkway. Horn Lake Animal Hospital offers cancer evaluation and care planning and describes consulting with veterinary oncologists in its network. Ask which treatment the local team can provide and when it would refer your pet. <a href="https://www.thepethospitalsms.com/site/veterinary-services-hattiesburg-petal/oncology">Parkway oncology</a> · <a href="https://www.hornlakeanimal.com/services/advanced-care/oncology">Horn Lake oncology</a></p>
</section>
<section id="surgery"><h2>Tumor surgery</h2>
<p>Magnolia Veterinary Surgery in Tupelo lists large mass removal and selected procedures for anal sac, bladder, nasal, rectal and thyroid tumors. Call to ask about the proposed procedure and whether to send imaging or pathology results ahead of the visit. North Mississippi Pet Emergency in Tupelo handles selected urgent tumor problems after hours and refers ongoing cancer treatment. <a href="https://magnoliavetsurgery.com/procedures">Magnolia</a> · <a href="https://nmspetemergency.com/our-services/cancer-tumor-emergencies/">North Mississippi Pet Emergency</a></p>
<p>The clinics below describe the operations they perform. Ask about your pet’s tumor location, the surgical plan and how the practice handles pathology.</p>
</section>
<section id="radiation"><h2>Radiation and travel</h2>
<p>Mississippi State University’s accreditation report documents veterinary radiation at its Veterinary Specialty Center in Starkville. The current oncology service page does not list a radiation appointment, so call 662-325-1351 to ask about access before making travel plans. LSU in Baton Rouge and Auburn University in Alabama publish veterinary radiation services with linear accelerators. MedVet Mandeville lists board-certified medical oncologists for families seeking care in southeast Louisiana. Before traveling, ask whether the receiving team will review the records in advance, how many visits the proposed treatment would require and which follow-up care your local veterinarian can handle. <a href="https://www.vetmed.msstate.edu/sites/www.vetmed.msstate.edu/files/2021-09/MSU%20CVM%20COE%20Self%20Study%20Report.pdf#page=37">Mississippi State University accreditation report</a> · <a href="https://www.lsu.edu/vetmed/news/2024/linear_accelerator.php">LSU radiation service</a> · <a href="https://www.vetmed.auburn.edu/clinical-services/bailey-small-animal-teaching-hospital/oncology/">Auburn University oncology</a> · <a href="https://www.medvet.com/location/mandeville/">MedVet Mandeville</a></p>
</section>
<section id="clinics"><h2>Clinics by service</h2>
{"".join(groups)}
</section>
<p class="ri-notice">Public sources reviewed December 12, 2026. Confirm the treatment, clinician, availability and costs directly with the practice. Use the <a href="/matcher/centers/">oncology care finder</a> to compare clinics or the <a href="/matcher/">clinical trials finder</a> to search for studies by diagnosis.</p>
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
    print(f"MS_STATE_GUIDE_OK locations={len(records)} chemotherapy={len(chemotherapy)}")


if __name__ == "__main__":
    generate(ROOT / "seo/site")
