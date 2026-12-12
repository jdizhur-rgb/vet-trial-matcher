import csv
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent / "vet-trial-matcher"
RUN = "nm-care-20261212"
DATE = "2026-12-12"
REVIEW = f"research/audit-runs/{RUN}/review.json"


def git_read(path):
    return subprocess.check_output(["git", "-C", str(REPO), "show", f"HEAD:{path}"], text=True)


def save(filename, payload):
    (ROOT / filename).write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


baseline = {
    row["source_id"]: row
    for row in json.loads(git_read("data/oncology_centers_supplemental.json"))["centers"]
    if row["region"] == "NM" and row["country"] == "USA"
}
sha = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
assert set(baseline) == {"vca-9377c919", "veterinary-cancer-care", "yucca-veterinary-medical-center"}

with (ROOT / "verified-candidates.tsv").open(newline="") as source:
    audited = list(csv.DictReader(source, delimiter="\t"))

proposals = []
for candidate in audited:
    supporting_urls = list(filter(None, candidate["supporting"].split("|")))
    row = {
        "source_id": candidate["id"],
        "name": candidate["name"],
        "city": candidate["city"],
        "street": candidate["street"],
        "postal_code": candidate["zip"],
        "phone": candidate["phone"],
        "country": "USA",
        "region": "NM",
        "website": candidate["website"],
        "verification_url": candidate["source"],
        "supporting_urls": supporting_urls,
        "services": candidate["services"].split("|"),
        "latitude": None,
        "longitude": None,
        "coordinates_unknown": True,
        "coordinate_source": "Exact building coordinates were not verified.",
        "availability_note": candidate["note"],
        "last_verified": DATE,
        "audit_run_id": RUN,
        "review_reference": REVIEW,
        "source": "Public branch procedure, location and contact evidence",
    }
    if not row["postal_code"]:
        row["postal_code_unknown"] = True
    if candidate["clinician"]:
        row["clinicians"] = [candidate["clinician"]]
    proposals.append({
        "source_id": row["source_id"], "operation": "add", "row": row,
        "review_date": DATE, "urls": list(dict.fromkeys([candidate["source"], *supporting_urls])),
        "branch_facts": candidate["note"],
    })


def update(source_id, services, note, evidence, urls, source_scope_provenance=None):
    before = baseline[source_id]
    desired = {
        "services": services,
        "availability_note": note,
        "last_verified": DATE,
        "audit_run_id": RUN,
        "review_reference": REVIEW,
        "supporting_urls": list(dict.fromkeys([*before.get("supporting_urls", []), *urls])),
    }
    if source_scope_provenance:
        desired["service_scope_provenance"] = source_scope_provenance
    return {
        "source_id": source_id,
        "operation": "update",
        "review_date": DATE,
        "urls": urls,
        "fields": {
            field: {"old": before.get(field), "new": value}
            for field, value in desired.items()
            if before.get(field) != value
        },
        "branch_facts": evidence,
    }


vca = "https://vcahospitals.com/veterinary-care/specialty"
vcc = "https://vetcancercare.com"
yucca = "https://yuccavet.com"
proposals.extend([
    update("vca-9377c919",
        ["Medical oncology", "Chemotherapy", "Immunotherapy", "Radiation oncology", "Surgery"],
        "The Holly Avenue hospital lists specialty tumor surgery and radiation oncology. Call the oncology team at 505-296-2982 to confirm the available treatment technique and appointment.",
        "Hospital story, dedicated radiation page and employer hiring notice corroborate the Holly Avenue radiation listing. The specialty surgery body confirms tumor/cancer removal. No radiation technique, machine model, radiation clinician or current availability inferred. Sponsor lists the branch as ELIAS-authorized; the clinic has not stated current intake or local allocation of all steps. Oncology direct number is separate from the main line.",
        [vca + "/hospital", vca + "/departments/oncology", vca + "/departments/oncology/radiation-treatment", vca + "/departments/surgery", "https://eliasanimalhealth.com/available-locations/"],
        "Branch hospital and radiation pages list radiation at the Holly Avenue hospital. Confirm current appointment, radiation technique and treating clinician directly with oncology."),
    update("veterinary-cancer-care",
        ["Medical oncology", "Chemotherapy", "ECT", "Immunotherapy", "Targeted therapy", "Genomic profiling", "ONCEPT"],
        "Owners can book directly. The first visit is in person. The practice lists chemotherapy, electrochemotherapy and the ONCEPT melanoma vaccine. It coordinates follow-up with local veterinarians and refers radiation therapy elsewhere.",
        "The clinic names Kelly as an oncology diplomate, describes in-clinic IV chemotherapy, names ONCEPT and lists ECT in both clinic FAQ and service material. Explicit radiation referral is not local delivery. No fresh review of restricted clinical-trials URL.",
        [vcc + "/services/", vcc + "/faq/", vcc + "/our-team/"]),
    update("yucca-veterinary-medical-center",
        ["Local oncology care", "Chemotherapy", "Surgery"],
        "The Belen practice lists chemotherapy and soft-tissue tumor removal. Call or request a consultation to check the available regimen, treating veterinarian and appointment.",
        "The dedicated Belen oncology page confirms the existing chemotherapy listing. The separate surgery page explicitly lists tumor removal as local soft-tissue surgery. No oncology credential or regimen inferred.",
        [yucca + "/veterinary-oncology-belen-nm/", yucca + "/veterinary-surgery-belen-nm/"]),
])

rows_by_id = {**baseline}
for proposal in proposals:
    identity = proposal["source_id"]
    if proposal["operation"] == "add":
        assert identity not in rows_by_id
        rows_by_id[identity] = proposal["row"]
    else:
        row = rows_by_id[identity].copy()
        row.update({field: pair["new"] for field, pair in proposal["fields"].items()})
        rows_by_id[identity] = row

assert len(rows_by_id) == 26 and len({(row["city"], row["street"], row["phone"]) for row in rows_by_id.values()}) == 26
assert sum("Medical oncology" in row["services"] for row in rows_by_id.values()) == 2
assert sum("Chemotherapy" in row["services"] for row in rows_by_id.values()) == 3
assert sum("Radiation oncology" in row["services"] for row in rows_by_id.values()) == 1
assert sum("ECT" in row["services"] for row in rows_by_id.values()) == 1
save("proposed_changes.json", {"run_id": RUN, "territory": "NM", "base_sha": sha, "review_date": DATE, "proposed_changes": proposals})
save("preview_rows.json", list(rows_by_id.values()))
print(f"base {sha[:8]} | 23 additions | 3 reviews | {len(rows_by_id)} exact clinical locations")
