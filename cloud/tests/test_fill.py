"""Fill through the server's API: the weeks of ? and ?5-10 boxes chosen to meet each person's funded FTE targets, with
misses and unfilled boxes reported, in one step that Undo takes back whole."""
import pytest
from test_server import Api, team, client, timed, undo, you, item_assignment     # noqa: F401 (fixtures)


def plan(t, *tasks):
    """Tasks under the team fixture's goal, each (title, (start year, start week, end year, end week))."""
    out = [timed(t['ann'], t['task'], tasks[0][1])]
    for title, when in tasks[1:]:
        it = t['ann'].ok('post', f"/api/proposals/{t['pid']}/items", dict(title=title, parent_id=t['goal']['id']))['item']
        out.append(timed(t['ann'], it, when))
    return out


def put(t, task, fill=None, weeks=None, member='bob', unfunded=None, **kw):
    body = dict(kw, **({'is_team': True} if member == 'team' else {'member_id': t['bob_m']['id'] if member == 'bob' else ann_id(t)}))
    if fill is not None: body['fill'] = fill
    if weeks is not None: body['weeks'] = weeks
    if unfunded is not None: body['unfunded'] = unfunded
    return t['ann'].ok('post', f"/api/items/{task['id']}/assignments", body)['assignment']


def ann_id(t): return next(m['id'] for m in t['ann'].ok('get', f"/api/proposals/{t['pid']}")['members'] if m['short_id'] == 'PI')


def target(t, who, values):
    m = next(m for m in t['ann'].ok('get', f"/api/proposals/{t['pid']}")['members'] if m['id'] == who)
    t['ann'].ok('patch', f"/api/members/{who}", dict(version=m['version'], targets=values))


def fill(t): return t['ann'].ok('post', f"/api/proposals/{t['pid']}/fill")


def weeks(t, a): return item_assignment(t['ann'], t['pid'], a['id'])['weeks']


def funded(t, who, year):
    p = t['ann'].ok('get', f"/api/proposals/{t['pid']}")
    return p['computed']['people'][str(who)]['per_year'][year - 1][2]


Y1 = (1, 1, 1, 52)


def test_one_box_meets_its_target_and_undo_takes_the_fill_back(team):
    task, = plan(team, ('Task A1', Y1))
    a = put(team, task, '?')
    target(team, team['bob_m']['id'], [0.25, None, None])
    out = fill(team)
    assert (out['filled'], out['changed'], out['notes']) == (1, 1, [])
    assert weeks(team, a) == 13 and funded(team, team['bob_m']['id'], 1) == 0.25
    assert you(team['ann'], team['pid'])['undo'] == 'filling the ? weeks'
    undo(team['ann'], team['pid'])
    assert weeks(team, a) == 0 and item_assignment(team['ann'], team['pid'], a['id'])['fill'] == '?'


def test_ranges_aim_for_their_middle_and_bare_boxes_share_equally(team):
    t1, t2, t3 = plan(team, ('Task A1', Y1), ('Task A2', Y1), ('Task A3', Y1))
    r, b1, b2 = put(team, t1, '?5-10'), put(team, t2, '?'), put(team, t3, '?')
    target(team, team['bob_m']['id'], [0.5, None, None])                       # 26 weeks
    assert fill(team)['notes'] == []
    assert weeks(team, r) == pytest.approx(7.5, abs=0.15)
    assert weeks(team, b1) == pytest.approx(weeks(team, b2), abs=0.15)
    assert weeks(team, r) + weeks(team, b1) + weeks(team, b2) == pytest.approx(26, abs=0.25)


def test_typed_weeks_stay_and_unfunded_weeks_come_on_top(team):
    t1, t2 = plan(team, ('Task A1', Y1), ('Task A2', Y1))
    typed, box = put(team, t1, weeks=10), put(team, t2, '?', unfunded=13)
    target(team, team['bob_m']['id'], [0.3, None, None])                       # 15.6 funded weeks: 10 typed and 5.6 chosen
    assert fill(team)['notes'] == []
    assert weeks(team, typed) == 10 and funded(team, team['bob_m']['id'], 1) == 0.3
    assert 4.3 <= weeks(team, box) <= 6.9                                      # the 13 unfunded weeks don't count against it


def test_a_range_too_small_is_reported_with_its_reason(team):
    task, = plan(team, ('Task A1', Y1))
    a = put(team, task, '?1-3')
    target(team, team['bob_m']['id'], [0.5, None, None])
    out = fill(team)
    assert weeks(team, a) == 3
    assert [(m['year'], m['target']) for m in out['missed']] == [(1, 0.5)]
    assert 'top of their ranges' in out['notes'][0] and 'Bob Bobson (co-I 1), year 1' in out['notes'][0]


def test_boxes_without_a_target(team):
    t1, t2 = plan(team, ('Task A1', Y1), ('Task A2', Y1))
    bare, ranged = put(team, t1, '?'), put(team, t2, '?4-6')
    out = fill(team)
    assert weeks(team, bare) == 0 and weeks(team, ranged) == 5
    assert [u['assignment_id'] for u in out['unfilled']] == [bare['id']] and 'left unfilled' in out['notes'][0]


def test_a_team_box_is_one_number_for_everyone_not_named(team):
    task, = plan(team, ('Task A1', Y1))
    a = put(team, task, '?', member='team')
    for who in (ann_id(team), team['bob_m']['id']): target(team, who, [0.25, None, None])
    assert fill(team)['notes'] == []
    assert weeks(team, a) == 13
    assert funded(team, ann_id(team), 1) == funded(team, team['bob_m']['id'], 1) == 0.25


def test_a_box_across_years_cannot_meet_different_targets(team):
    task, = plan(team, ('Task A1', (1, 1, 2, 52)))
    put(team, task, '?')
    target(team, team['bob_m']['id'], [0.25, 0.75, None])
    out = fill(team)
    assert sorted(m['year'] for m in out['missed']) == [1, 2]
    assert all('other years' in n for n in out['notes'])


def test_a_target_off_the_rounding_steps_says_so(team):
    task, = plan(team, ('Task A1', Y1))
    put(team, task, '?')
    target(team, team['bob_m']['id'], [0.27, None, None])
    out = fill(team)
    assert len(out['missed']) == 1 and 'steps of 0.05' in out['notes'][0]


def test_collaborator_targets_are_ignored(team):
    task, = plan(team, ('Task A1', Y1))
    put(team, task, '?5-9')
    cat = team['ann'].ok('post', f"/api/proposals/{team['pid']}/members", dict(person_id=team['people']['cat']['id'], role='collaborator'))['member']
    target(team, cat['id'], [0.5, None, None])
    out = fill(team)
    assert out['ignored'] == [cat['id']] and any('collaborator is always unfunded' in n for n in out['notes'])


def test_nothing_to_fill_is_refused_and_changes_nothing(team):
    task, = plan(team, ('Task A1', Y1))
    put(team, task, weeks=4)
    out = team['ann'].no('post', f"/api/proposals/{team['pid']}/fill", code='nothing')
    assert '?5-10' in out['message']


def test_anyone_on_the_work_plan_may_fill_but_not_others(team):
    task, = plan(team, ('Task A1', Y1))
    put(team, task, '?4-6')
    team['bob'].ok('post', f"/api/proposals/{team['pid']}/fill")
    team['dan'].no('post', f"/api/proposals/{team['pid']}/fill")


def test_unfunded_weeks_do_not_move_the_funded_figure(team):
    """Funded and unfunded FTE are rounded separately, so 2 unfunded weeks (0.04 FTE) leave a 0.5 funded target reachable."""
    task, = plan(team, ('Task A1', Y1))
    a = put(team, task, '?', unfunded=2)
    target(team, team['bob_m']['id'], [0.5, None, None])
    assert fill(team)['notes'] == [] and weeks(team, a) == 26 and funded(team, team['bob_m']['id'], 1) == 0.5
