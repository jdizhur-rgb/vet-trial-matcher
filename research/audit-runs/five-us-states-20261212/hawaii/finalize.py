"""Build the Hawaii guide preview and reconstruct the run receipt."""
from collections import Counter
from pathlib import Path
import json
import re
import sys
import tempfile

base = Path(__file__).resolve().parent
repo = base.parent / 'vet-trial-matcher'
sys.path.insert(0, str(repo/'seo'))
import oncology_hawaii

p = json.loads((base/'proposed_changes.json').read_text())
verified = '2026-12-12'
scope = {
    'Honolulu County': {'islands': ['Oʻahu'], 'discovery': 'Honolulu, Hawaiʻi Kai, Kailua, Kaneohe, Pearl City, Aiea, Waipahu, Ewa Beach, Kapolei, Mililani, Wahiawa, Waialua and Waianae. Professional specialist pages and VCA branch inventory reviewed.'},
    'Maui County': {'islands': ['Maui','Molokaʻi','Lānaʻi'], 'discovery': 'Kahului, Kihei, Kula, Lahaina, Wailuku, Makawao, Hana/Haiku search, Molokai Humane Society and Lānaʻi Veterinary Care. Local surgery and chemotherapy on Maui and a Kauaʻi/Maui/Hawaiʻi Island mobile route; named service questions elsewhere.'},
    'Hawaiʻi County': {'islands': ['Hawaiʻi Island'], 'discovery': 'Hilo, Keaau, Pahoa, Kailua-Kona, North Kohala, Kamuela/Waimea, Paauilo, Honokaa, Waikoloa, Captain Cook and Pahala/Naalehu leads. Big Island community roster and Pahoa clinic referral list supplemented the directories.'},
    'Kauaʻi County': {'islands': ['Kauaʻi','Niʻihau'], 'discovery': 'Lihue, Kilauea, Kalaheo, Kapaa, Waimea, Koloa and Hanalei discovery. No documented oncology route for Niʻihau was found.'},
    'Kalawao County': {'islands': ['Molokaʻi (Kalaupapa)'], 'discovery': 'Molokaʻi / Kalawao separately queried. No public oncology provider or recurring referral program at Kalaupapa was established.'},
}
directory_sources = [
    'https://thevetatlas.com/vets/hawaii/',
    'https://petgrid.vet/vets/hawaii',
    'https://hawaiivetmed.org/business-directory/businesses/clinics/',
    'https://hawaiivetmed.org/business-directory/businesses/clinics/page/2/',
    'https://hawaiivetmed.org/business-directory/businesses/clinics/page/3/',
    'https://hawaiivetmed.org/business-directory/businesses/clinics/page/4/',
    'https://vcahospitals.com/find-a-hospital/location-directory',
    'https://dab.hawaii.gov/ai/nivetfac/',
    'https://cathavenhawaii.org/resources/big-island-resources/big-island-veterinarians/',
    'https://www.pahoaanimalhospital.com/uploads/1/3/2/6/132610786/veterinary_clinics___rescue_services_contact_information.pdf',
    'https://islanddogmagazine.com/wp-content/uploads/2026/02/IDM-2026-Oahu-Vet-Directory.pdf',
    'https://vetcancersociety.org/resources/pet-owners/find-a-veterinary-oncologist/',
    'https://vetcancersociety.org/wp-content/uploads/2024/08/Radiation-Facilities-List.pdf',
    'https://acvr.org/dashboard/news/find-a-specialist-resource-returns/',
    'https://www.cca.hawaii.gov/pvl/boards/veterinary/',
    'https://eliasanimalhealth.com/available-locations/',
]
coverage = dict(run_id=p['run_id'],territory='HI',review_date=verified,baseline_sha=p['baseline_sha'],
    counties=scope, directory_sources=directory_sources,
    source_methods=['native directory and service-page reads', 'indexed clinic-authored extended page bodies', 'structured local business discovery', 'professional credential directories', 'news, local referrals and owner-facing directories as leads'],
    observed_initial_pass=dict(directory_pages_attempted=61,directory_http_200=61,directory_locality_labels=32,
        vet_atlas_distinct_listing_strings=137,primary_root_urls=114,linked_service_urls=69,http_200_roots_and_services=148,lexical_positive_pages=42),
    initial_pass_archive_note='Counts are reconstructed from observed first-executor outputs. The executor restart lost the original native caches and generalized query export. Links in the candidate receipt are retained from the source review. See new directory readback if present.',
    limits=['Discovery directories contain duplicates, retired individuals, shelters and out-of-state noise. Screening and lexical hits are not primary treatment confirmations.',
            'A returned clinic-owned public page can support the positive branch facts recorded. Indexed primary body access is distinct from a native visit.',
            'No outreach was sent and no appointment, independent license verification or statewide service census is claimed.'])
review = [
('VCA Pearl City','active medical oncology and chemotherapy, prior RT and immunotherapy tags owner-preserved','Does Pearl City currently run a local external-beam unit with a radiation oncologist, and administer ONCEPT locally? Owned pages describe a LINAC but no local radiation clinician or recent operation was confirmed; Veterinary Practice News describes a historical Hawaiʻi referral gap.',['https://vcahospitals.com/family/specialty/departments/oncology/radiation-oncology-services-overview','https://vcahospitals.com/family/specialty/team','https://www.veterinarypracticenews.com/cancer-center-offers-latest-diagnostic-treatment-services/','https://vetcancersociety.org/wp-content/uploads/2024/08/Radiation-Facilities-List.pdf']),
('VERC Honolulu','active medical and surgical oncology','A historical ECT brochure uses the former Kapahulu address, and a generic directory mentions radiation. Neither modality is currently confirmed at 345 N. Nimitz.',['https://www.verchawaii.com/services/oncology','https://doczz.net/doc/7581809/verc---veterinary-emergency---referral-center-of-hawaii','https://www.hinowdaily.com/2026/12/02/ellie-maes-story-comprehensive-cancer-care-through-collaborative-specialty-care/']),
('VCA Gentle Vets','existing chemotherapy retained, lump surgery established','The branch lists chemotherapy. Confirm actual protocol, treating veterinarian and availability.',['https://vcahospitals.com/gentle-vets/services/advanced-care/chemotherapy']),
('VCA University Honolulu','surgery only','Legacy secondary chemotherapy claim lacks current branch confirmation.',['https://vcahospitals.com/university-hi','https://www.petcancercenter.org/HI_Hawaii_Honolulu_VCA_University_Animal_Hospital.html']),
('VCA Kapolei','generic surgery only, no card','Which tumor procedures, if any, are offered by this branch?',['https://vcahospitals.com/kapolei']),
('At Home Animal Hospital Kahului','physical chemotherapy and surgery','The practice’s oncology page does not identify the oncologist by name. Verify credentials and any mobile chemotherapy separately.',['https://mauivet.com/services/pet-chemotherapy','https://mauivet.com/']),
('Makawao Veterinary Clinic','local chemotherapy, immunotherapy and surgery','Confirm specific vaccine brand, drug availability and treating veterinarian.',['https://makawaovet.com/chemotherapy-cancer-care/']),
('Animal Care and Wellness Center Kula','local chemotherapy','Confirm individual regimens and whether the soft-tissue service includes tumor surgery.',['https://warmvet.com/services/pet-chemotherapy','https://warmvet.com/services/pet-soft-tissue-surgery']),
('Keauhou Veterinary Hospital','local chemotherapy','Determine local drug protocols and specific tumor surgery offerings.',['https://keauhouvet.com/comprehensive-care/oncology/','https://keauhouvet.com/surgery/']),
('Molokai Humane Society','local referral starting point only','Cancer-related biopsy, treatment and surgical scope are unconfirmed.',['https://www.molokaihumanesociety.org/services/','https://www.mauihumanesociety.org/county-contract-faq/']),
('Lānaʻi Veterinary Care','local referral starting point only','Mobile treatment center has a surgery suite. Current tumor procedure and chemotherapy scope are unconfirmed.',['https://lanaiveterinarycare.com/']),
('Kapaʻau Veterinary Center','separate from Kohala Vet Clinic','No explicit tumor-removal procedure established for this address.',['https://www.kapaauveterinarycenter.com/','https://www.kohalavetclinic.com/']),
('Aloha Veterinary Center Hilo','general laser and orthopedic surgery only','Oncology surgery and biopsy scope remain unconfirmed.',['https://www.alohavetcenter.com/services/surgery.html']),
('Mililani Mauka Veterinary Clinic','cryosurgery of unspecified scope','Confirm which mass or neoplastic indications it handles.',['https://www.mililanivet.com/services']),
('Pet Hospitals of Hawaii network','branch allocation unconfirmed','General and specialty surgery at network level does not establish which identified branch provides specific tumor surgery or anti-cancer drugs.',['https://www.pethospitalsofhawaii.com/','https://www.pethospitalsofhawaii.com/makai-about-us.html']),
('Haiku Veterinary Clinic','geographic alias excluded','The named veterinary source is in Kaneohe, Oʻahu, rather than the Maui locality.',['https://kaneohevets.com/']),
('Lee Animal Hospital','out of state excluded','Named tumor surgeries belong to an Orange, California clinic; dog names triggered Hawaiian search.',['https://leeanimalhospital.com/surgery-cases/','https://leeanimalhospital.com/contact/']),
('Kalawao / Niʻihau','no qualifying public listing established','No recurring local companion-animal oncology contact, treatment clinic or referral arrangement could be verified.',['https://dab.hawaii.gov/ai/nivetfac/','https://hawaiivetmed.org/business-directory/businesses/clinics/']),
]
unresolved = [dict(candidate=name, disposition=disposition, exact_question=question, urls=urls) for name, disposition, question, urls in review]
all_rows = [*p['add'], *(u['new'] for u in p['update'])]
coverage['counts'] = dict(Counter(r.get('location_type','physical') for r in all_rows))
coverage['counts']['chemotherapy'] = sum('Chemotherapy' in r['services'] for r in all_rows)
receipt = dict(run_id=p['run_id'],territory='HI',baseline_sha=p['baseline_sha'],review_date=verified,
    completed=False,statewide_public_source_pass=True, coverage='coverage.json',
    confirmed_additions=[dict(id=r['source_id'],evidence=r['availability_note'],urls=[r['verification_url'],*r.get('supporting_urls',[])]) for r in p['add']],
    existing_reconciliation=[dict(id=r['new']['source_id'],evidence=r['new']['availability_note'],urls=[r['new']['verification_url'],*r['new'].get('supporting_urls',[])]) for r in p['update']],
    unresolved=unresolved, limits=coverage['limits'])
for name,payload in [('coverage.json',coverage),('review.json',receipt)]:
    (base/name).write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n')

full = json.loads((repo/'data/oncology_centers.json').read_text())
updates = {u['old']['name']:u['new'] for u in p['update']}
reconciled = [updates.get(r['name'],r) if r['country']=='USA' and r['region']=='HI' else r for r in full['centers']]
full['centers'] = reconciled + p['add']
assert len({(r['name'].casefold(), r['postal_code']) for r in full['centers']}) == len(full['centers'])
with tempfile.TemporaryDirectory(dir=base) as tmp:
    root = Path(tmp)
    (root/'data').mkdir()
    (root/'data'/'oncology_centers.json').write_text(json.dumps(full))
    oncology_hawaii.ROOT = root
    oncology_hawaii.generate(root/'preview')
    page = (root/'preview'/'veterinary-oncology'/'hawaii'/'index.html').read_text()
assert page.count('class="ri-listing"')==29
assert page.count('rel="canonical"')==1
assert 'href="tel:"' not in page
assert '28 clinic locations' in page and '8 list chemotherapy' in page
assert all(page.count(f'data-source-id="{row["source_id"]}"') == 1 for row in all_rows)
schema_parts = re.findall(r'<script type="application/ld\+json">(.*?)</script>',page,re.S)
assert any(json.loads(part).get('numberOfItems') == 29 for part in schema_parts)
(base/'hawaii-oncology-guide.html').write_text(page)
print('Preview has canonical URL, 29 distinct cards, no empty calls, and ItemList count of 29.')
