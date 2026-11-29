from copy import deepcopy
from csv import DictReader
from io import StringIO

import pytest
from fastapi.testclient import TestClient

from manual_delta.api import app
from manual_delta.pipeline import cases, execute


@pytest.fixture
def work_order():
    return deepcopy(cases()['normal'])


def test_draft_language_does_not_replace_market_specific_packaging(work_order):
    response = execute(work_order)
    ranked = {row['id'] for row in response['results']}
    assert 'YH-G2/2026B/5.4' not in ranked
    excluded = {row['id']:row for row in response['decision']['rejected']}
    assert excluded['YH-G2/2026B/5.4']['code'] == 'LANGUAGE_UNRELATED'
    assert excluded['YH-G2/2026B/5.4']['operator_action_required'] is False


def test_later_published_edit_cannot_leak_into_document_evidence(work_order):
    base = execute(work_order)
    later = deepcopy(work_order['notices'][0])
    later.update(edition='2099X', published_at='2099-01-01T00:00:00+08:00')
    for clause in later['clauses']:
        clause['text'] = '2099 版。'
    work_order['notices'].append(later)
    changed = execute(work_order)
    assert changed['results'] == base['results']
    assert changed['stages']['notice_timeline']['inactive']['UNPUBLISHED'] == 1 + base['stages']['notice_timeline']['inactive'].get('UNPUBLISHED',0)


def test_changed_query_returns_explainable_signals_and_readable_excerpt(work_order):
    work_order['query'] = '５００ 容量'
    report = execute(work_order)
    stage = report['stages']['clause_postings']
    assert '500' in stage['expanded_terms']
    assert stage['routing'][0]['via_text']
    evidence = report['stages']['citation_offsets']['rows']
    for item in evidence:
        for citation, context in zip(item['citations'], item['contexts'], strict=True):
            assert item['text'][citation['start']:citation['end']] == citation['quote']
            first, last = context['match_at']
            assert context['text'][first:last] == citation['quote']


def test_exemption_proof_keeps_operator_tasks_for_incomplete_drawings(work_order):
    work_order['ticket'].update(channels=['试用'], volume='0.100', panels=[])
    report = execute(work_order)
    assert report['decision']['readiness'] == 'REVIEW_REQUIRED'
    tasks = report['decision']['operator_checklist']
    assert any(task.get('reason') == 'MISSING_PANEL_LAYOUT' for task in tasks)
    assert any(task.get('field') == 'panels' for task in tasks)
    routes = report['stages']['label_exemptions']['routed_counts']
    assert routes['review'] == 1


def test_case_semantic_limit_is_audited_separately_from_api_page_size(work_order):
    work_order['limit'] = 1
    result = execute(work_order)
    assert result['result_count'] == 1
    assert len(result['decision']['omitted_sections']) == 2
    assert {value['reason'] for value in result['decision']['omitted_sections']} == {'OUTPUT_LIMIT'}
    api_only = execute(cases()['normal'], limit=1)
    assert api_only['result_count'] == 3 and len(api_only['results']) == 1
    assert api_only['decision']['omitted_sections'] == []


def test_export_preserves_clause_identifiers_and_sort_order():
    api = TestClient(app)
    exported = api.get('/api/export/normal.csv')
    assert exported.status_code == 200
    decoded = list(DictReader(StringIO(exported.text)))
    assert [row['id'] for row in decoded] == [row['id'] for row in api.get('/api/replay/normal').json()['results']]
    assert all(row['notice'] and row['edition'] and row['citations'] for row in decoded)


def test_unknown_sales_market_preserves_diagnostics_with_no_false_matches(work_order):
    work_order['ticket']['market'] = '北江'
    report = execute(work_order)
    assert report['results'] == []
    assert report['decision']['readiness'] == 'NO_IN_SCOPE_EVIDENCE'
    assert report['stages']['notice_timeline']['inactive']['OTHER_MARKET'] > 0
    assert report['decision']['quality']['recall'] == 0


@pytest.mark.parametrize('capacity,keeps_clause', [('0.250',True),('0.249',False)])
def test_trial_pack_volume_threshold_uses_converted_millilitres(work_order, capacity, keeps_clause):
    work_order['ticket'].update(channels=['试用'], volume=capacity, volume_unit='L')
    report = execute(work_order)
    inspect_id = 'YH-G2/2026B/4.1'
    selected = {row['id'] for row in report['results']}
    assert (inspect_id in selected) is keeps_clause
    if not keeps_clause:
        exclusion = next(row for row in report['decision']['rejected'] if row['id'] == inspect_id)
        assert exclusion['code'] == 'TRIAL-250'
        assert exclusion['decision'] == 'exempt'
        assert '容积 < 250 mL' in exclusion['facts']


def test_overlapping_revisions_block_only_the_disputed_notice(work_order):
    alternate = deepcopy(work_order['notices'][0])
    alternate['edition'] = '2026C'
    work_order['notices'].append(alternate)
    result = execute(work_order)
    disputes = result['stages']['notice_timeline']['disputes']
    assert any(record['id'] == 'YH-G2' for record in disputes)
    assert all(row['notice'] != 'YH-G2' for row in result['results'])
    assert result['decision']['readiness'] == 'REVIEW_REQUIRED'


def test_replay_is_stable_when_unrelated_json_objects_are_reordered(work_order):
    original = execute(work_order)
    ticket = work_order['ticket']
    work_order['ticket'] = dict(reversed(list(ticket.items())))
    again = execute(work_order)
    assert original['run_id'] == again['run_id']
    assert original['results'] == again['results']
    assert original['decision'] == again['decision']


def test_grade_bounds_fail_explicitly_instead_of_inflating_offline_quality(work_order):
    work_order['review_grades']['YH-G2/2026B/2.4'] = 'nan'
    response = TestClient(app).post('/api/run', json=work_order)
    assert response.status_code == 422
    assert '人工相关度' in response.json()['detail']


def test_published_notice_revision_is_identifiable_after_roundtrip(work_order):
    api = TestClient(app)
    request = api.post('/api/run', json=work_order).json()
    stored = request['stages']['notice_timeline']['editions']
    revision = next(row for row in stored if row['notice'] == 'YH-G2')
    assert revision['version'] == '2026B' and revision['sections'] == 4
    assert revision['through_exclusive'] is None
    assert revision['published_at'].endswith('+00:00')
