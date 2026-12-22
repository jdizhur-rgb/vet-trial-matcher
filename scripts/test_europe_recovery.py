#!/usr/bin/env python3
"""Offline regression proof for the independently accepted six-country recovery.

The old logical-content hashes are committed so shallow CI checkouts do not
need an older git object or live source/network access to prove preservation.
"""
import ast
import copy
import hashlib
import json
import tempfile
from collections import Counter
from pathlib import Path

from build_oncology_center_catalog import center_match
from integrate_europe_recovery import all_country_gate, OWN_KEYS, TELE_FIELDS
from validate_europe_worker_result import FILES

ROOT = Path(__file__).resolve().parents[1]
RUN_ID = 'eu6-recovery-20261018T020312Z'
BASE = ROOT / 'research/audit-runs' / RUN_ID
COUNTRIES = ('Austria', 'Czechia', 'Poland', 'Germany', 'France', 'Netherlands')


def read(path):
    return json.loads(path.read_text())


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def sha(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def before_ri_finish(rows, path):
    """Validate and remove the two accepted October23 RI additions only."""
    manifest = read(ROOT / 'research/audit-runs/ri-finish-20261023/baseline-projection.json')
    spec = manifest['collections'][path]
    changes = {c['id']: c for c in spec['changes']}
    assert set(changes) == {'ri-hope-veterinary-care', 'ri-cumberland-animal-hospital'}
    assert len(rows) == spec['after_count']
    result, seen = [], set()
    for row in rows:
        identity = row.get(spec['key'])
        if identity not in changes:
            result.append(row)
            continue
        assert identity not in seen
        seen.add(identity)
        assert changes[identity]['before'] is None
        assert sha(row) == changes[identity]['after_sha256'], identity
    assert seen == set(changes)
    assert len(result) == spec['before_count']
    return result


def before_later_ri_pass(rows, path):
    """Project the exact accepted RI delta out of the historical EU proof.

    Every changed current row is checked first. The original European counts,
    hashes, dates and branch-identity assertions below remain unchanged.
    """
    for run in (
        'ks-ar-care-20261221',
        'ia-ne-care-followup-20261221',
        'ia-ne-care-20261221',
        'ri-providence-pcc-20261216',
        'five-us-states-coverage-20261212',
        'five-us-states-deep-followup-20261212',
        'five-us-states-20261212',
        'ak-care-20261212', 'de-vt-wv-deep-review-20261212',
        'wv-roster-2026-reconciliation', 'wv-followup-20261212', 'wv-care-20261212',
        'vt-followup-20261212',
        'de-care-20261212', 'nh-care-20261211',
        'vt-finish-20261125', 'vt-care-20261125',
        'maine-care-followup-20261109', 'maine-care-20261109',
        'germany-care-20261107', 'ct-care-statewide-20261106',
    ):
        directory = ROOT / 'research/audit-runs' / run
        spec = read(directory / 'baseline-projection.json')['collections'][path]
        identity_key = 'id' if path.endswith('source_inventory.json') else 'source_id'
        changes = {row['id']: row for row in spec['changes']}
        assert len(rows) == spec['after_count']
        prior, seen = [], set()
        for row in rows:
            identity = row.get(identity_key)
            change = changes.get(identity)
            if change is None:
                prior.append(row)
                continue
            assert identity not in seen and sha(row) == change['after_sha256'], identity
            seen.add(identity)
            if change['before'] is not None:
                prior.append(copy.deepcopy(change['before']))
        assert seen == set(changes) and len(prior) == spec['before_count']
        rows = prior
    followup = ROOT / 'research/audit-runs/ct-care-20261106'
    spec = read(followup / 'baseline-projection.json')['collections'][path]
    identity_key = 'id' if path.endswith('source_inventory.json') else 'source_id'
    added = {r['id']: r['after_sha256'] for r in spec['changes']}
    assert len(rows) == spec['after_count']
    assert {r[identity_key]: sha(r) for r in rows if r.get(identity_key) in added} == added
    rows = [r for r in rows if r.get(identity_key) not in added]
    assert len(rows) == spec['before_count']
    ctroot = ROOT / 'research/audit-runs/ct-care-20261105'
    ct = read(ctroot / 'baseline-projection.json')['collections'][path]
    ctids = {r['source_id'] for r in read(ctroot / 'review.json')['changes']}
    changes = {r['id']: r for r in ct['changes']}
    assert set(changes) == ctids and len(rows) == ct['after_count']
    seen, prior = set(), []
    for row in rows:
        identity = row.get('id' if path.endswith('source_inventory.json') else 'source_id')
        change = changes.get(identity)
        if change is None:
            prior.append(row)
            continue
        assert identity not in seen and sha(row) == change['after_sha256'], identity
        seen.add(identity)
        if change['before'] is not None:
            prior.append(copy.deepcopy(change['before']))
    assert seen == ctids and len(prior) == ct['before_count']
    rows = prior
    # Reverse the exact three follow-up additions before the first SD proof.
    finishroot = ROOT / 'research/audit-runs/sd-finish-20261101'
    finish = read(finishroot / 'baseline-projection.json')['collections'][path]
    finishids = {r['source_id'] for r in read(finishroot / 'proposed-records.json')}
    changes = {r['id']: r for r in finish['changes']}
    assert len(finishids) == 3 and set(changes) == finishids
    assert len(rows) == finish['after_count']
    seen, prior = set(), []
    for row in rows:
        identity = row.get(finish['key'])
        if identity not in changes:
            prior.append(row)
            continue
        assert identity not in seen and sha(row) == changes[identity]['after_sha256'], identity
        assert changes[identity]['before'] is None
        seen.add(identity)
    assert seen == finishids and len(prior) == finish['before_count']
    rows = prior
    # Reverse the exact South Dakota rows before the frozen earlier proofs.
    sdroot = ROOT / 'research/audit-runs/sd-care-20261101'
    sd = read(sdroot / 'baseline-projection.json')['collections'][path]
    sdids = {r['source_id'] for f in ('proposed-records.json', 'existing-updates.json')
             for r in read(sdroot / f)}
    assert len(sdids) == 20 and len(rows) == sd['after_count']
    sdchanges = {r['id']: r for r in sd['changes']}
    assert set(sdchanges) == sdids
    sdrows, sdseen = [], set()
    for row in rows:
        identity = row.get(sd['key'])
        change = sdchanges.get(identity)
        if change is None:
            sdrows.append(row)
            continue
        assert identity not in sdseen and sha(row) == change['after_sha256'], identity
        sdseen.add(identity)
        if change['before'] is not None:
            sdrows.append(copy.deepcopy(change['before']))
    assert sdseen == sdids and len(sdrows) == sd['before_count']
    rows = sdrows
    # Reverse the exact later MA reconciliation before the frozen earlier
    # projections. Accepted indexed-primary evidence retains its source limits.
    resolveroot = ROOT / 'research/audit-runs/ma-resolve26-20261028'
    resolve = read(resolveroot / 'baseline-projection.json')['collections'][path]
    resolve_ids = {r['source_id'] for f in ('proposed-records.json', 'existing-updates.json')
                   for r in read(resolveroot / f)}
    assert len(resolve_ids) == 18 and len(rows) == resolve['after_count']
    resolve_changes = {r['id']: r for r in resolve['changes']}
    assert set(resolve_changes) == resolve_ids
    resolved_rows, resolved_seen = [], set()
    for row in rows:
        identity = row.get(resolve['key'])
        change = resolve_changes.get(identity)
        if change is None:
            resolved_rows.append(row)
            continue
        assert identity not in resolved_seen and sha(row) == change['after_sha256'], identity
        resolved_seen.add(identity)
        if change['before'] is not None:
            resolved_rows.append(copy.deepcopy(change['before']))
    assert resolved_seen == resolve_ids and len(resolved_rows) == resolve['before_count']
    rows = resolved_rows
    # Reverse the four individually reviewed MA follow-up additions and two
    # failed source-attempt updates before the original MA projection.
    finishroot = ROOT / 'research/audit-runs/ma-finish-20261028'
    finish = read(finishroot / 'baseline-projection.json')['collections'][path]
    expected_finish = {r['source_id'] for r in read(finishroot / 'proposed-records.json')}
    assert len(expected_finish) == 4
    if finish['key'] == 'id':
        expected_finish |= {'animal-cancer-care-specialists', 'integrity-veterinary-center'}
    assert len(rows) == finish['after_count']
    changes_finish = {r['id']: r for r in finish['changes']}
    assert set(changes_finish) == expected_finish
    projected_finish, seen_finish = [], set()
    for row in rows:
        identity = row.get(finish['key'])
        change = changes_finish.get(identity)
        if change is None:
            projected_finish.append(row)
            continue
        assert identity not in seen_finish and sha(row) == change['after_sha256'], identity
        seen_finish.add(identity)
        if change['before'] is not None:
            projected_finish.append(copy.deepcopy(change['before']))
    assert seen_finish == expected_finish
    assert len(projected_finish) == finish['before_count']
    rows = projected_finish
    # Reverse only the individually accepted Massachusetts rows; keep the
    # original European/Minnesota counts and hashes below unchanged.
    maroot = ROOT / 'research/audit-runs/ma-care-20261028'
    ma = read(maroot / 'baseline-projection.json')['collections'][path]
    expected_ma = {r['source_id'] for name in ('published-records.json', 'existing-updates.json')
                   for r in read(maroot / name)}
    assert len(expected_ma) == 80
    if ma['key'] == 'id':
        expected_ma.add('integrity-veterinary-center')
    assert len(rows) == ma['after_count']
    changes_ma = {r['id']: r for r in ma['changes']}
    assert set(changes_ma) == expected_ma
    projected_ma, seen_ma = [], set()
    for row in rows:
        identity = row.get(ma['key'])
        change = changes_ma.get(identity)
        if change is None:
            projected_ma.append(row)
            continue
        assert identity not in seen_ma and sha(row) == change['after_sha256'], identity
        seen_ma.add(identity)
        if change['before'] is not None:
            projected_ma.append(copy.deepcopy(change['before']))
    assert seen_ma == expected_ma and len(projected_ma) == ma['before_count']
    rows = projected_ma
    # Exact accepted Minnesota additions/reconciliations, reversed before the
    # frozen historical country proof. Other current rows must remain identical.
    mnroot = ROOT / 'research/audit-runs/mn-care-20261027'
    mn = read(mnroot / 'baseline-projection.json')['collections'][path]
    expected = {r['source_id'] for name in ('published-records.json', 'existing-updates.json')
                for r in read(mnroot / name)}
    assert len(expected) == 49
    assert len(rows) == mn['after_count']
    changes = {r['id']: r for r in mn['changes']}
    assert set(changes) == expected
    projected, seen = [], set()
    for row in rows:
        identity = row.get(mn['key'])
        change = changes.get(identity)
        if change is None:
            projected.append(row)
            continue
        assert identity not in seen and sha(row) == change['after_sha256'], identity
        seen.add(identity)
        if change['before'] is not None:
            projected.append(copy.deepcopy(change['before']))
    assert seen == expected and len(projected) == mn['before_count']
    rows = projected
    # Independently reviewed Wyoming followup: four additions and one existing
    # location's surgical evidence. Freeze the earlier Wyoming projection too.
    follow = read(ROOT / 'research/audit-runs/wy-finish-20261026/baseline-projection.json')['collections'][path]
    assert len(rows) == follow['after_count']
    delta = {c['id']: c for c in follow['changes']}
    assert set(delta) == {'wy-animal-health-center-laramie', 'wy-elevate-animal-care',
                          'wy-western-veterinary-service-big-piney',
                          'wy-heartland-animal-clinic-mobile',
                          'vca-spring-creek-animal-care-hospital'}
    assert sum(c['before'] is None for c in delta.values()) == 4
    projected, seen = [], set()
    for row in rows:
        identity = row.get(follow['key'])
        change = delta.get(identity)
        if change is None:
            projected.append(row)
            continue
        assert identity not in seen and sha(row) == change['after_sha256'], identity
        seen.add(identity)
        if change['before'] is not None:
            projected.append(copy.deepcopy(change['before']))
    assert seen == set(delta)
    rows = projected
    assert len(rows) == follow['before_count']
    # Exact Wyoming data deltas, independently reviewed on October26. Validate
    # each accepted current row before restoring the unchanged historical proof.
    wy = read(ROOT / 'research/audit-runs/wy-care-20261026/baseline-projection.json')['collections'][path]
    assert len(rows) == wy['after_count']
    changes = {c['id']: c for c in wy['changes']}
    expected = {r['source_id'] for r in read(ROOT / 'research/audit-runs/wy-care-20261026/published-records.json')} | {
        'altitude-veterinary-hospital', 'casper-animal-medical-center',
        'vca-spring-creek-animal-care-hospital'}
    assert set(changes) == expected and len(expected) == 24
    assert sum(c['before'] is None for c in changes.values()) == 21
    projected, seen = [], set()
    for row in rows:
        identity = row.get(wy['key'])
        change = changes.get(identity)
        if change is None:
            projected.append(row)
            continue
        assert identity not in seen and sha(row) == change['after_sha256'], identity
        seen.add(identity)
        if change['before'] is not None:
            projected.append(copy.deepcopy(change['before']))
    assert seen == expected
    rows = projected
    assert len(rows) == wy['before_count']
    # One independently verified Cavalier surgery addition; all prior hashes stay frozen.
    extra = read(ROOT / 'research/audit-runs/nd-extra-20261024/baseline-projection.json')['collections'][path]
    assert len(rows) == extra['after_count']
    assert extra['id'] == 'nd-gilbertson-veterinary-clinic'
    added = [r for r in rows if r.get(extra['key']) == extra['id']]
    assert len(added) == 1 and sha(added[0]) == extra['after_sha256']
    rows = [r for r in rows if r.get(extra['key']) != extra['id']]
    assert len(rows) == extra['before_count']
    # Four later ND surgery locations and the exact Red River surgery update.
    nd_finish = read(ROOT / 'research/audit-runs/nd-finish-20261024/baseline-projection.json')['collections'][path]
    assert len(rows) == nd_finish['after_count']
    delta = {c['id']: c for c in nd_finish['changes']}
    assert set(delta) == {'nd-enderlin-veterinary-clinic', 'nd-valley-veterinary-hospital-fargo',
                         'nd-two-rivers-veterinary-hospital', 'nd-new-salem-veterinary-clinic',
                         'red-river-animal-emergency-hospital-referral-center'}
    assert sum(c['before'] is None for c in delta.values()) == 4
    projected, seen = [], set()
    for row in rows:
        identity = row.get(nd_finish['key'])
        change = delta.get(identity)
        if change is None:
            projected.append(row)
            continue
        assert identity not in seen and sha(row) == change['after_sha256'], identity
        seen.add(identity)
        if change['before'] is not None:
            projected.append(copy.deepcopy(change['before']))
    assert seen == set(delta)
    rows = projected
    assert len(rows) == nd_finish['before_count']
    # Inverse-project only the exact accepted ND data delta. Existing historical
    # European/RI/NE hashes and counts below remain frozen.
    nd = read(ROOT / 'research/audit-runs/nd-care-20261024/baseline-projection.json')['collections'][path]
    assert len(rows) == nd['after_count']
    changes = {c['id']: c for c in nd['changes']}
    expected_count = 16 if path.endswith('source_inventory.json') else 15
    assert len(changes) == expected_count
    assert sum(c['before'] is None for c in changes.values()) == 13
    result, seen = [], set()
    for row in rows:
        identity = row.get(nd['key'])
        change = changes.get(identity)
        if change is None:
            result.append(row)
            continue
        assert identity not in seen
        seen.add(identity)
        assert sha(row) == change['after_sha256'], identity
        if change['before'] is not None:
            result.append(copy.deepcopy(change['before']))
    assert seen == set(changes)
    rows = result
    assert len(rows) == nd['before_count']
    # Remove only the eight individually reviewed Nebraska additions after
    # verifying their exact current hashes. Historical European/RI proof stays frozen.
    ne = read(ROOT / 'research/audit-runs/ne-care-20261023/baseline-projection.json')['collections'][path]
    assert len(rows) == ne['after_count']
    changes = {c['id']: c for c in ne['changes']}
    assert len(changes) == 8
    added = [r for r in rows if r.get(ne['key']) in changes]
    assert len(added) == 8
    assert all(sha(r) == changes[r[ne['key']]]['after_sha256'] for r in added)
    rows = [r for r in rows if r.get(ne['key']) not in changes]
    assert len(rows) == ne['before_count']
    # Exact independently accepted Foster addition; historical baselines stay frozen.
    spec = read(ROOT / 'research/audit-runs/ri-six-final-20261023/baseline-projection.json')['collections'][path]
    assert spec['id'] == 'ri-foster-veterinary-clinic'
    assert len(rows) == spec['after_count']
    added = [r for r in rows if r.get(spec['key']) == spec['id']]
    assert len(added) == 1 and sha(added[0]) == spec['after_sha256']
    rows = [r for r in rows if r.get(spec['key']) != spec['id']]
    assert len(rows) == spec['before_count']
    rows = before_ri_finish(rows, path)
    manifest = read(ROOT / 'research/audit-runs/ri-care-20261022/baseline-projection.json')
    spec = manifest['collections'][path]
    key = spec['key']
    assert len(rows) == spec['after_count']
    changes = {c['id']: c for c in spec['changes']}
    assert len(changes) == 11
    assert sum(c['before'] is None for c in changes.values()) == 10
    assert set(changes) == {'ocean-state-veterinary-specialists'} | {
        r['source_id'] for r in read(ROOT / 'research/audit-runs/ri-care-20261022/published-records.json')
    }
    result, seen = [], set()
    for row in rows:
        change = changes.get(row.get(key))
        if change is None:
            result.append(row)
            continue
        assert row[key] not in seen, row[key]
        seen.add(row[key])
        assert sha(row) == change['after_sha256'], (row[key], 'unreviewed later RI drift')
        if change['before'] is not None:
            result.append(copy.deepcopy(change['before']))
    assert seen == set(changes)
    assert len(result) == spec['before_count']
    return result


def tele_rows():
    module = ast.parse((ROOT / 'seo/oncology_teleconsultations.py').read_text())
    return ast.literal_eval(next(node.value for node in module.body
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'ROWS'
                                               for t in node.targets)))


def expect_rejected(root, approval):
    try:
        all_country_gate(root, approval)
    except AssertionError:
        return
    raise AssertionError('Incomplete/replayed fixture passed the publication gate')


def test_gate():
    with tempfile.TemporaryDirectory(prefix='eu6-gate-test-') as temp:
        root = Path(temp)
        run = root / 'research/audit-runs' / 'test-run'
        run.mkdir(parents=True)
        approval = {'run_id': 'test-run', 'independent_parent_review': True,
                    'all_assigned_countries_research_complete': True, 'packages': []}
        assignments = []
        for slot, country in enumerate(COUNTRIES, 1):
            ident = dict(run_id='test-run', slot=slot, country=country, baseline_sha='fixture-baseline')
            assignments.append(ident)
            worker = run / f'worker-{slot}'
            worker.mkdir()
            obj = {**ident, 'counts': dict(assigned=1, processed=1, fully_verified=1),
                   'research_complete': True, 'coverage_complete': True,
                   'coverage': {'fixture': 'complete'}, 'changes': []}
            for name in FILES:
                (worker / name).write_text('Fixture report; not real research.'
                    if name.endswith('.md') else json.dumps(obj))
            hashes = {n: hashlib.sha256((worker / n).read_bytes()).hexdigest() for n in FILES}
            agent = f'/fixture/worker-{slot}'
            receipt = {**ident, 'agent_id': agent, 'parent_accepted': True,
                       'research_complete': True, 'available_remaining': 0,
                       'report_sha256': hashes['report.md']}
            (run / f'worker-acceptance-{slot}.json').write_text(json.dumps(receipt))
            approval['packages'].append(dict(slot=slot, country=country, agent_id=agent,
                package=str(worker.relative_to(root)), file_sha256=hashes))
        (run / 'assignments.json').write_text(json.dumps({'assignments': assignments}))
        all_country_gate(root, approval)
        for key in OWN_KEYS:
            path = run / 'worker-4/remaining.json'
            obj = read(path)
            obj[key] = ['documented accessible unfinished source']
            path.write_text(json.dumps(obj))
            approval['packages'][3]['file_sha256']['remaining.json'] = hashlib.sha256(path.read_bytes()).hexdigest()
            expect_rejected(root, approval)
            del obj[key]
            path.write_text(json.dumps(obj))
            approval['packages'][3]['file_sha256']['remaining.json'] = hashlib.sha256(path.read_bytes()).hexdigest()
        partial = copy.deepcopy(approval)
        partial['packages'].pop()
        expect_rejected(root, partial)
        partial = copy.deepcopy(approval)
        partial['all_assigned_countries_research_complete'] = False
        expect_rejected(root, partial)
        partial = copy.deepcopy(approval)
        del partial['packages'][0]['file_sha256']['queries.json']
        expect_rejected(root, partial)
        receipt_path = run / 'worker-acceptance-2.json'
        obj = read(receipt_path)
        obj['country'] = 'Germany'
        receipt_path.write_text(json.dumps(obj))
        expect_rejected(root, approval)


def test_data():
    approval, integration, proof = [read(BASE / name) for name in
        ('publication-approval.json', 'integration.json', 'baseline-preservation.json')]
    assert approval['all_assigned_countries_research_complete'] is True
    assert integration['all_six_gate'] is True
    assert len(approval['packages']) == 6
    for slot, country in enumerate(COUNTRIES, 1):
        package = next(x for x in approval['packages'] if x['slot'] == slot)
        accepted = read(BASE / f'worker-acceptance-{slot}.json')
        assert package['country'] == accepted['country'] == country
        assert accepted['parent_accepted'] and accepted['research_complete']
        assert accepted['available_remaining'] == 0
        assert accepted['agent_id'] == package['agent_id']
        assert accepted['report_sha256'] == package['file_sha256']['report.md']
        assert set(FILES).issubset(package['file_sha256'])
    applied = integration['applied']
    news = [x for x in applied if x['operation'] == 'NEW']
    updates = [x for x in applied if x['operation'] == 'UPDATE']
    assert len(news) == 680 and len(updates) == 79
    assert len({x['source_id'] for x in updates}) == 53
    assert not integration['already_applied'] and len(integration['deferred']) == 4
    catalog = read(ROOT / 'data/oncology_centers.json')
    public = before_later_ri_pass(catalog['centers'], 'data/oncology_centers.json')
    supp = before_later_ri_pass(read(ROOT / 'data/oncology_centers_supplemental.json')['centers'],
                               'data/oncology_centers_supplemental.json')
    inventory = before_later_ri_pass(read(ROOT / 'data/oncology_care_source_inventory.json')['sources'],
                                    'data/oncology_care_source_inventory.json')
    care_new = {x['source_id']: x for x in news if 'record_sha256' in x}
    assert len(care_new) == 678 and len(public) == 1579
    assert catalog['last_verified'] == proof['baseline_catalog_date']
    for rows in (public, supp):
        for sid, change in care_new.items():
            hits = [r for r in rows if r.get('source_id') == sid]
            assert len(hits) == 1, sid
            row = hits[0]
            actual = hashlib.sha256(json.dumps(row, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
            assert actual == change['record_sha256'], (sid, 'clinical/schema drift or unintended merge')
    new_rows = [r for r in public if r.get('source_id') in care_new]
    assert Counter(r['location_type'] for r in new_rows) == proof['new_care_types']
    for row in new_rows:
        if row['location_type'] == 'network':
            assert not any(row.get(k) for k in ('street', 'city', 'postal_code', 'latitude', 'longitude'))
            assert row['branch_availability'] == 'confirm_before_booking' and row['branch_finder_url']
        if row['location_type'] == 'mobile':
            assert row['service_area'] and row['latitude'] is None and row['longitude'] is None
        if row.get('coordinates_unknown'):
            assert row['latitude'] is None and row['longitude'] is None and row['coordinate_source']
        expected_date = ('2026-10-17' if row['source_id'] in proof['new_source_date_exceptions_actual_retained17Oct']
                         else care_new[row['source_id']]['checked_at'][:10])
        assert row['last_verified'] == expected_date, (row['source_id'], 'source date drift')
    for deferred in integration['deferred']:
        assert not any(r.get('source_id') == deferred['source_id'] for r in public)
    def reversed_rows(rows):
        old_rows = copy.deepcopy([r for r in rows if r.get('source_id') not in care_new])
        for change in updates:
            if change['field'].startswith('teleconsultation.'):
                continue
            hits = [r for r in old_rows if r.get('source_id') == change['source_id']]
            assert len(hits) == 1
            assert hits[0].get(change['field']) == change['new_value']
            hits[0][change['field']] = change['old_value']
        return old_rows
    old_public, old_supp = reversed_rows(public), reversed_rows(supp)
    assert len(old_public) == proof['baseline_public_rows']
    assert sha(sorted(old_public, key=canonical)) == proof['baseline_public_reversed_delta_sha256']
    assert len(old_supp) == proof['baseline_supplemental_rows']
    assert sha(old_supp) == proof['baseline_supplemental_reversed_delta_sha256']
    prefix = proof['baseline_inventory_rows']
    assert sha(inventory[:prefix]) == proof['baseline_inventory_unchanged_prefix_sha256']
    assert len(inventory) == prefix + 680
    assert {r['id'] for r in inventory[prefix:]} == {x['source_id'] for x in news}
    tele = tele_rows()
    assert len(tele) == 66 and sum(r[5] == 'Vet only' for r in tele) == 15
    assert sum(not r[5].startswith('Vet only') for r in tele) == 50
    assert all(r[1] == 'France' and r[5] == 'Vet only' for r in tele[64:])
    old_tele = [list(r) for r in tele[:64]]
    ix = next(i for i, r in enumerate(tele[:64]) if r[1] == 'Germany' and r[2].startswith('HaustierDocs'))
    for change in updates:
        if change['field'].startswith('teleconsultation.'):
            index = TELE_FIELDS[change['field'].split('.', 1)[1]]
            assert old_tele[ix][index] == change['new_value']
            old_tele[ix][index] = change['old_value']
    assert sha(old_tele) == proof['baseline_tele_reversed_delta_sha256']
    pairs = read(ROOT / 'data/oncology_care_distinct_sites.json')['pairs']
    springdale_pair = [pair for pair in pairs if pair.get('review_reference') ==
                       'research/audit-runs/ks-ar-care-20261221/review.json']
    assert len(springdale_pair) == 1
    assert set(springdale_pair[0]['source_ids']) == {
        'ar-ozark-veterinary-specialty-care', 'ar-midwest-animal-dental-oral-surgery-springdale',
    }
    a, b = [next(row for row in catalog['centers'] if row.get('source_id') == identity)
            for identity in springdale_pair[0]['source_ids']]
    assert a['region'] == b['region'] == 'AR' and a['city'] == b['city'] == 'Springdale'
    assert a['phone'] != b['phone']
    assert not center_match(a, b) and not center_match(b, a)
    pairs = [pair for pair in pairs if pair not in springdale_pair]
    omaha_pair = [pair for pair in pairs if pair.get('review_reference') ==
                  'research/audit-runs/ia-ne-care-20261221/review.json']
    assert len(omaha_pair) == 1
    assert set(omaha_pair[0]['source_ids']) == {
        'ne-the-ridge-veterinary-clinic', 'ne-ridgeview-animal-hospital',
    }
    a, b = [next(row for row in catalog['centers'] if row.get('source_id') == identity)
            for identity in omaha_pair[0]['source_ids']]
    assert a['region'] == b['region'] == 'NE'
    assert a['street'] != b['street'] and a['phone'] != b['phone']
    assert not center_match(a, b) and not center_match(b, a)
    pairs = [pair for pair in pairs if pair not in omaha_pair]
    coverage_pairs = [pair for pair in pairs if pair.get('review_reference') ==
                      'research/audit-runs/five-us-states-coverage-20261212/review.json']
    assert len(coverage_pairs) == 3
    for pair in coverage_pairs:
        a, b = [next(row for row in catalog['centers'] if row.get('source_id') == identity)
                for identity in pair['source_ids']]
        assert a['region'] == b['region'] and a['region'] in {'ID', 'MT'}
        assert a['phone'] != b['phone'] and a['street'] != b['street']
        assert not center_match(a, b) and not center_match(b, a)
    pairs = [pair for pair in pairs if pair not in coverage_pairs]
    continuation_pairs = [pair for pair in pairs if pair.get('review_reference') ==
                          'research/audit-runs/five-us-states-deep-followup-20261212/review.json']
    assert len(continuation_pairs) == 8
    for pair in continuation_pairs:
        a, b = [next(row for row in catalog['centers'] if row.get('source_id') == identity)
                for identity in pair['source_ids']]
        assert a['region'] == b['region'] and a['region'] in {'HI', 'MS'}
        assert a['phone'] != b['phone'] and a['street'] != b['street']
        assert not center_match(a, b) and not center_match(b, a)
    pairs = [pair for pair in pairs if pair not in continuation_pairs]
    current_run_pairs = [pair for pair in pairs if pair.get('review_reference') ==
                         'research/audit-runs/five-us-states-20261212/review.json']
    assert len(current_run_pairs) == 4
    for pair in current_run_pairs:
        a, b = [next(row for row in catalog['centers'] if row.get('source_id') == identity)
                for identity in pair['source_ids']]
        assert a['region'] == b['region'] and a['region'] in {'ID', 'MT', 'NM'}
        assert a['phone'] != b['phone'] and a['street'] != b['street']
        assert not center_match(a, b) and not center_match(b, a)
    pairs = [pair for pair in pairs if pair not in current_run_pairs]
    morgantown_pair = [pair for pair in pairs if pair.get('review_reference') ==
                       'research/audit-runs/de-vt-wv-deep-review-20261212/review.json']
    assert len(morgantown_pair) == 1
    general, feline = [next(row for row in catalog['centers'] if row.get('source_id') == identity)
                       for identity in ('morgantown-veterinary-care', 'wv-feline-veterinary-care-morgantown')]
    assert set(morgantown_pair[0]['source_ids']) == {general['source_id'], feline['source_id']}
    assert general['phone'] != feline['phone'] and general['street'] != feline['street']
    assert feline['species'] == ['Cat'] and feline['services'] == ['Surgery']
    assert not center_match(general, feline) and not center_match(feline, general)
    pairs = [pair for pair in pairs if pair not in morgantown_pair]
    delaware_pairs = [pair for pair in pairs
                     if pair.get('review_reference') == 'research/audit-runs/de-care-20261212/review.json']
    assert {frozenset(pair['source_ids']) for pair in delaware_pairs} == {
        frozenset(('bluepearl-pet-hospital-christiana', 'de-humane-animal-partners-stanton')),
        frozenset(('de-main-street-veterinary-clinic', 'de-companion-animal-veterinary-associates')),
        frozenset(('de-vca-newark-animal-hospital', 'de-vca-kirkwood-animal-hospital')),
    }
    delaware = {row.get('source_id'): row for row in catalog['centers']
                if row['country'] == 'USA' and row['region'] == 'DE'}
    for pair in delaware_pairs:
        first, second = (delaware[identity] for identity in pair['source_ids'])
        assert first['street'] != second['street'] and first['phone'] != second['phone']
        assert not center_match(first, second) and not center_match(second, first)
    assert 'Chemotherapy' in delaware['bluepearl-pet-hospital-christiana']['services']
    assert delaware['de-humane-animal-partners-stanton']['services'] == ['Surgery']
    pairs = [pair for pair in pairs if pair not in delaware_pairs]
    vt_pair = [p for p in pairs if set(p['source_ids']) == {
        'mount-anthony-veterinary-hospital', 'vt-west-mountain-animal-hospital'}]
    assert len(vt_pair) == 1
    vt_a, vt_b = [next(r for r in catalog['centers'] if r.get('source_id') == sid)
                  for sid in vt_pair[0]['source_ids']]
    assert vt_a['street'] == '832 West Road' and vt_b['street'] == '1726 Harwood Hill Road'
    assert vt_a['phone'] == '802-442-4324' and vt_b['phone'] == '802-447-7723'
    assert 'Surgery' in vt_a['services'] and 'Chemotherapy' not in vt_a['services']
    assert 'Chemotherapy' in vt_b['services']
    assert not center_match(vt_a, vt_b) and not center_match(vt_b, vt_a)
    pairs = [p for p in pairs if p is not vt_pair[0]]
    sturbridge = [p for p in pairs if set(p['source_ids']) == {
        'ma-sturbridge-general', 'ma-vsc-sturbridge'}]
    assert len(sturbridge) == 1
    st_a, st_b = [next(r for r in catalog['centers'] if r.get('source_id') == sid)
                  for sid in sturbridge[0]['source_ids']]
    assert st_a['street'] == '6 Cedar Street' and st_b['street'] == '173 & 175 Charlton Road'
    assert st_a['phone'] == '508-347-7374' and st_b['phone'] == '774-241-3111'
    assert not center_match(st_a, st_b) and not center_match(st_b, st_a)
    pairs = [p for p in pairs if p is not sturbridge[0]]
    ma_pair = [p for p in pairs if set(p['source_ids']) == {
        'ma-vca-lynnfield', 'ma-vca-wakefield'}]
    assert len(ma_pair) == 1
    a_ma, b_ma = [next(r for r in catalog['centers'] if r.get('source_id') == sid)
                  for sid in ma_pair[0]['source_ids']]
    assert a_ma['street'] == '19 Main Street' and b_ma['street'] == '60 Audubon Road'
    assert a_ma['phone'] == '781-334-4161' and b_ma['phone'] == '781-245-0045'
    assert not center_match(a_ma, b_ma) and not center_match(b_ma, a_ma)
    pairs = [p for p in pairs if p is not ma_pair[0]]
    mn_pair = [p for p in pairs if set(p['source_ids']) == {
        'mn-alexandria-veterinary-clinic', 'mn-animal-doctor-alexandria'}]
    assert len(mn_pair) == 1
    current = catalog['centers']
    a, b = [next(r for r in current if r.get('source_id') == sid)
            for sid in mn_pair[0]['source_ids']]
    assert a['street'] != b['street'] and a['phone'] != b['phone']
    assert not center_match(a, b) and not center_match(b, a)
    pairs = [p for p in pairs if p is not mn_pair[0]]
    ct_pairs = [pair for pair in pairs if pair.get('review_reference') ==
                'research/audit-runs/ct-care-statewide-20261106/review.json']
    assert len(ct_pairs) == 3
    for pair in ct_pairs:
        a, b = [next(r for r in current if r.get('source_id') == sid) for sid in pair['source_ids']]
        assert a['region'] == b['region'] == 'CT'
        assert a['street'] != b['street'] and a['phone'] != b['phone']
        assert not center_match(a, b) and not center_match(b, a)
    pairs = [pair for pair in pairs if pair not in ct_pairs]
    assert len(pairs) == 78
    for pair in pairs:
        a, b = [next(r for r in public + supp if r.get('source_id') == sid) for sid in pair['source_ids']]
        assert not center_match(a, b) and not center_match(b, a)
    # Different arbitrary IDs still deduplicate a genuinely identical branch.
    a = dict(source_id='unreviewed-a', name='Example Veterinary Clinic', street='1 Example Street',
             city='Example City', country='Austria', region='Vienna', phone='+431234567', postal_code='1234')
    b = {**a, 'source_id': 'unreviewed-b'}
    assert center_match(a, b) and center_match(b, a)


if __name__ == '__main__':
    test_gate()
    test_data()
    print('EUROPE_RECOVERY_OK six-country fail-closed gate; 680 NEW; 53 UPDATE identities/79 fields; baseline hashes and 78 exact identity pairs preserved')
