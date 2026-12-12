import json
import re
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent


def read(path):
    return json.loads((D/path).read_text())


def bundles(pattern):
    by_id = {}
    for path in sorted(D.glob(pattern)):
        for line in path.read_text().splitlines():
            row = json.loads(line)
            by_id[row['candidate_id']] = row
    return by_id


raw = read('raw-roster.json')
candidates = read('clinic-union.json')
named = bundles('name-pass-*.jsonl')
identities = bundles('current-identity-*.jsonl')
homes = bundles('clinic-owned-home-*.jsonl')
children = bundles('clinic-owned-procedure-*.jsonl')
confirmed_base = json.loads((D.parent/'preview_rows.json').read_text())
confirmed_delta = read('supplemental-delta.json')['additions']
confirmed = {re.sub(r'\D','',r['phone']): r for r in confirmed_base+confirmed_delta}
verified_by_id = {
    '8fbbfbe1430bcf9f': 'nm-los-lunas-animal-clinic',
    '6ad7d7c0381001dc': 'nm-malaherd-veterinary-hospital',
    '1bab8f7e83f25934': 'nm-salazar-road-veterinary-clinic',
    '720f4752a60c31aa': 'nm-veterinary-dentistry-oral-surgery',
}
alias_map = {
    '7494e691f46f2589': ('d7bc1c2e67f318b6', 'Banfield Albuquerque NE has the same distinct 8070 Academy Rd branch identity and route.'),
    '04bf0c960eb8c4fb': ('f107f6010e3e4274', 'Banfield Albuquerque NW has the same distinct 10248 Coors Bypass branch identity and route.'),
    '0347efba11ab47c2': ('ee3c83d7b75f81d1', 'VCA Town and Country at 8414 4th St NW in adjacent city labels.'),
    '9e3bdfefe7874c70': ('0384bf57dc9f3ab3', 'VCA Wyoming duplicate title and old address already retained in same entity cluster. Current clinic identifies 2740 Wyoming Blvd NE.'),
    '2084e7fb85ad0d0b': ('720f4752a60c31aa', 'Kris Bannon is the clinician for Veterinary Dentistry and Oral Surgery of New Mexico. Retain stale patient location evidence and the current Albuquerque move. Same public phone.'),
    'ae262c5e9a2d7ef4': ('2af22a05b7b9f53a', 'Legacy veterinarian-level row uses Valencia Animal Clinic website and public phone. Current surgery clinic at 1533 East River Rd.'),
    '70e24868ed6c4fba': ('4031f87242885333', 'Clinician-level directory row, same Alamogordo Animal Hospital domain, patient location and public phone.'),
    'e0c2bd65db84f2b1': ('7066be3583e47be7', 'The former VCA Veterinary Care 9901 Montgomery address is retained as historical identity evidence. Current primary and specialty operate from the Holly Avenue contact confirmed by VCA.'),
}
pending_policy = {
    'Banfield Pet Hospital': ('exact_branch_service_verification_pending','Branch files list mass/tumor removal with identical chain wording. Exact site-level delivery has no independent corroboration.'),
    "Rollin' Paws Mobile Vet Service": ('clinic_versus_mobile_procedure_unresolved','Owned surgery page lists mass removal. The practice has a Santa Fe site and house calls, but the page does not tie the operation to a delivery mode or exact procedure site.'),
    'Western Trails Veterinary Hospital PC': ('testimonial_with_current_procedure_unconfirmed','The clinic website republishes an owner testimonial about prior mass removal; current clinical service scope lacks an explicit comparable procedure.'),
    'Acequia Animal Hospital': ('third_party_chemotherapy_claim_unconfirmed','An older third-party text lists chemotherapy. Current owner service body does not confirm what is administered here.'),
    'Mesa Vista Veterinary Hospital': ('same_town_distinct_clinic','Current clinic in Raton has separate contact and general services. No current explicit tumor removal wording recovered. Do not attribute nearby Raton Veterinary Clinic tumor surgery to this clinic.'),
    'Smith Animal Clinic': ('wrong_market_result_only','Directory website resolves to Crown Point, Indiana. Current Roswell clinic services need exact confirmation.'),
    'The Animal Neurology & Imaging Center': ('procedure_scope_unresolved','Service identity and neurology expertise were found, but its current tumor-directed neurosurgery or radiation pathway remains unconfirmed.'),
    'Animal Clinic': ('wrong_market_service_page_excluded','The Animal Clinic in Santa Fe is the Cerrillos Road identity. The soft tissue surgery page claiming mass removal was for a similarly named Encinitas, California practice.'),
}
vca_ambiguous = {'VCA Wyoming Animal Hospital','VCA Ventana Animal Hospital','VCA Arrighetti Animal Hospital',
                 'VCA West Mesa Animal Hospital','VCA Town and Country Animal Hospital'}
noncore_explicit = re.compile(r'gentiva|compassus|heartland hospice|kindred hospice|presbyterian|'
                             r'precision surveys|willscot|vital records|department of agriculture|'
                             r'crematory|res new mexico|rock center|animal acupressure|'
                             r"paul.s veterinary supply|mesa cytology|dog training",re.I)

decisions=[]
for c in candidates:
    key=c['candidate_id']
    home=homes.get(key,{})
    secondary=named.get(key,{})
    identity=identities.get(key,{})
    linked=children.get(key,{}).get('observations',[])
    clinical_subpage=[obs for obs in linked if obs.get('body_lines',0)>0]
    accepted_exact=next((confirmed[p]['source_id'] for p in c['phones'] if p in confirmed), verified_by_id.get(key))
    decision={ 'candidate_id':key,'name':c['name'],'city_key':c['city_key'],
               'roster_sources':sorted({entry['directory'] for entry in c['roster_rows']}),
               'named_query_done':bool(secondary), 'named_query_result_count':len(secondary.get('results',[])),
               'current_identity_query_done':bool(identity), 'clinic_owner_page_attempted':home.get('route'),
               'clinic_owner_page_has_body':home.get('body_lines',0)>0,
               'linked_procedure_or_service_bodies':len(clinical_subpage) }
    if key in alias_map:
        decision['disposition']='verified_duplicate_or_legacy_alias'
        decision['same_entity_as'],decision['reason']=alias_map[key]
    elif accepted_exact:
        decision['disposition']='confirmed_clinic_record'
        decision['catalog_source_id']=accepted_exact
        decision['reason']='Exact current branch identity/contact and actionable service verified in the baseline or continuation proposal evidence.'
    elif c['name'] in pending_policy:
        decision['disposition'],decision['reason']=pending_policy[c['name']]
    elif c['name'] in vca_ambiguous:
        decision['disposition']='exact_branch_service_verification_pending'
        decision['reason']='Local surgery page uses chain-wide examples with no corroborating site-specific cancer surgery confirmation.'
    elif c.get('screening_hint') or noncore_explicit.search(c['name']):
        decision['disposition']='noncore_service_or_non_veterinary_category'
        decision['reason']='Roster identity primarily corresponds to another species, a non-treatment service, or a non-veterinary business. Revisit if exact companion cancer treatment evidence appears.'
    elif clinical_subpage:
        decision['disposition']='procedure_or_service_page_screened_no_confirmed_positive'
        decision['reason']='Reviewed linked clinic procedure/services material. No verified branch-specific oncology treatment or tumor-removal claim accepted in this pass.'
    elif home.get('body_lines',0)>0:
        decision['disposition']='clinic_owner_route_screened_procedure_scope_unconfirmed'
        decision['reason']='Readable clinic route did not establish a local cancer procedure. Exact additional procedure body remains unconfirmed.'
    elif home:
        decision['disposition']='clinic_route_body_unavailable'
        decision['reason']='Candidate clinic route was attempted but no usable body returned. Named and identity searches are in the receipt.'
    else:
        decision['disposition']='secondary_or_identity_lead_only'
        decision['reason']='Named procedure search and current identity checks did not yield a verified clinic-owned procedure route in this pass.'
    decisions.append(decision)

assert len(decisions)==len(candidates)==len(named)==256
count=Counter(r['disposition'] for r in decisions)
assert count['confirmed_clinic_record']==34 and count['verified_duplicate_or_legacy_alias']==8
coverage={
    'run_id':'nm-care-continuation-20261212','territory':'NM','review_date':'2026-12-12',
    'baseline_published_nm_locations':27,'verified_additions':len(confirmed_delta),'combined_locations':34,
    'directory_raw_counts':dict(Counter(x['directory'] for x in raw)),
    'directory_candidate_groups':len(candidates),'human_verified_alias_or_legacy_rows':len(alias_map),
    'distinct_candidate_groups_after_resolved_aliases':len(candidates)-len(alias_map),
    'candidate_status_counts':dict(sorted(count.items())),
    'named_procedure_queries':len(named),'identity_route_recovery_queries':len(identities),
    'candidate_owned_routes_attempted':len(homes),'candidate_owned_routes_returning_a_body':sum(x.get('body_lines',0)>0 for x in homes.values()),
    'candidate_procedure_menu_traversals':len(children),
    'candidate_procedure_traversals_returning_a_body':sum(any(z.get('body_lines',0)>0 for z in x.get('observations',[])) for x in children.values()),
    'targeted_fallback_route_check_receipts':['rural-and-regional-primary.json','rural-and-regional-next-primary.json','owned-route-fallback.json','../deeper-care-scope-queries.json'],
    'note':'Count records indicate the route and level of screening, not blanket absence, licensing certification, or a claim that open owner intake was contacted. The first 27 locations are preserved in the original report separately. The 7 additions are in the delta only.',
    'remaining':'See the candidate-level categories for route bodies unavailable or procedure unresolved. No clinic outreach or repeat access challenge was attempted; follow secure, current official routes if further public evidence is available.'
}
for filename,payload in [('candidate-dispositions.json',decisions),('continuation-coverage.json',coverage)]:
    (D/filename).write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(coverage,indent=2))
