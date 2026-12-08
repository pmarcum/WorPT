"""A timeline in several parts (for example a workshop each year): the weeks of effort are spread evenly over every week
the parts cover; parts that overlap or touch merge; the schedule tables mark each part; the task list gives the first
start and the last finish with a note; Fill, the checks, Undo, moves and snapshots all keep the parts."""
import json, re
import numpy as np
from test_server import Api, READ, client, team                         # noqa: F401 (fixtures)
from test_tables import proposal, person
from worpt.effort import Item, Assignment, Member, compute, parts_note
from worpt.store import segments_spec
from worpt.tables import build

WORKSHOP = [((1, 22), (1, 25)), ((2, 22), (2, 25)), ((3, 22), (3, 25))]           # 4 weeks each June, 3 years


def workshop(weeks=6, parts=WORKSHOP):
    return Item('Workshop', start=parts[0][0], end=parts[-1][1], parts=parts if len(parts) > 1 else None,
                assignments=[Assignment('a', weeks, lead=True)])


def test_the_weeks_are_spread_evenly_over_every_week_the_parts_cover():
    """6 weeks over 3 x 4 = 12 weeks: 0.5 a week, so 2 weeks in each year."""
    r = compute([Member('a', fte_accuracy=0.001)], [Item('G', children=[workshop()])], 3)
    assert np.allclose(r['year_fraction'][0], [1 / 3, 1 / 3, 1 / 3])
    assert np.allclose(r['weeks'][0, 0] * r['year_fraction'][0], [2, 2, 2])                     # weeks in each year
    uneven = [((1, 1), (1, 4)), ((2, 1), (2, 2))]                                   # 4 weeks, then 2: twice as much the first year
    r = compute([Member('a', fte_accuracy=0.001)], [Item('G', children=[workshop(6, uneven)])], 2)
    assert np.allclose(r['year_fraction'][0], [2 / 3, 1 / 3])


def test_more_weeks_than_the_parts_cover_is_a_problem_to_fix():
    r = compute([Member('a')], [Item('G', children=[workshop(13)])], 3)
    assert [c.message for c in r['checks'] if c.level == 'fix'] == ['a has 13 weeks of effort on a 12-week timeline, more than full time']


def test_parts_that_overlap_or_touch_merge_and_come_in_order():
    assert segments_spec([[[2, 1], [2, 4]], [[1, 1], [1, 10]], [[1, 5], [1, 12]]]) == [((1, 1), (1, 12)), ((2, 1), (2, 4))]
    assert segments_spec([[[1, 1], [1, 4]], [[1, 5], [1, 8]]]) == [((1, 1), (1, 8))]           # touching: one part
    assert segments_spec([[[1, 52], [1, 52]], [[2, 1], [2, 3]]]) == [((1, 52), (2, 3))]       # across the year's end too
    assert segments_spec('') == []


def test_the_note_says_yearly_or_how_many_parts():
    assert parts_note(workshop()) == 'yearly'
    assert parts_note(workshop(parts=[((1, 22), (1, 25)), ((3, 22), (3, 25))])) == '2 parts'      # a year skipped
    assert parts_note(workshop(parts=[((1, 22), (1, 25)), ((2, 20), (2, 25))])) == '2 parts'      # not the same weeks
    assert parts_note(workshop(parts=[((1, 22), (1, 25))])) == ''


def test_the_tables_mark_each_part_and_the_task_list_notes_it():
    P = proposal([Item('G', children=[workshop()])], [person('a', 'PI', 'Alpha')], n_years=3)
    out = build(P, ['isANONtasks', 'isANONschedule'])
    assert 'Workshop (yearly)' in out['isANONtasks'] and re.search(r'& \{\\color\{\\YearFontColor\}1\} & 2 & \{\\color\{\\YearFontColor\}3\} & 2 &', out['isANONtasks'])
    sched = out['isANONschedule']
    row = sched[sched.index('Workshop'):].split('\\\\')[0]
    one = build(proposal([Item('G', children=[workshop(parts=[((1, 22), (3, 25))])])], [person('a', 'PI', 'Alpha')], n_years=3), ['isANONschedule'])['isANONschedule']
    one_row = one[one.index('Workshop'):].split('\\\\')[0]
    filled = lambda r: r.count('TimelineColor') or r.count('cellcolor')
    assert 0 < filled(row) < filled(one_row)                                       # only the parts' quarters, not the gaps


def test_saved_tidied_undone_moved_and_kept_by_a_snapshot(team):
    ann, pid = team['ann'], team['pid']
    item = lambda iid: next(i for i in ann.ok('get', f'/api/proposals/{pid}')['items'] if i['id'] == iid)
    cat = ann.ok('post', f'/api/proposals/{pid}/items', dict(title='Meetings'))['item']
    t = ann.ok('post', f'/api/proposals/{pid}/items', dict(title='Workshop', parent_id=cat['id']))['item']
    ann.ok('patch', f'/api/items/{t["id"]}', dict(version=t['version'], segments=[[[2, 22], [2, 25]], [[1, 22], [1, 25]], [[1, 24], [1, 26]]]))
    it = item(t['id'])
    assert json.loads(it['segments']) == [[[1, 22], [1, 26]], [[2, 22], [2, 25]]] and (it['start_year'], it['start_week'], it['end_year'], it['end_week']) == (1, 22, 2, 25)
    assert ann.ok('get', f'/api/proposals/{pid}')['you']['undo'] == 'drawing the bar of "Workshop"'
    ann.ok('patch', f'/api/items/{t["id"]}', dict(version=it['version'], start_year=1, start_week=1, end_year=1, end_week=10))   # one timeline replaces the parts
    assert item(t['id'])['segments'] == ''
    ann.ok('post', f'/api/proposals/{pid}/undo')
    assert json.loads(item(t['id'])['segments'])[1] == [[2, 22], [2, 25]]
    sid = ann.ok('post', f'/api/proposals/{pid}/snapshots', dict(name='parts'))['snapshot']['id']
    ann.ok('patch', f'/api/items/{t["id"]}', dict(version=item(t['id'])['version'], segments=[]))
    assert item(t['id'])['start_year'] is None and item(t['id'])['segments'] == ''
    ann.ok('post', f'/api/snapshots/{sid}/restore')
    restored = next(i for i in ann.ok('get', f'/api/proposals/{pid}')['items'] if i['title'] == 'Workshop')
    assert len(json.loads(restored['segments'])) == 2
    ann.no('patch', f'/api/items/{restored["id"]}', dict(version=restored['version'], segments=[[[1, 30], [1, 20]]]), code='invalid')
    sub = ann.ok('post', f'/api/proposals/{pid}/items', dict(title='Day 1', parent_id=restored['id'], effort_destination='new_child'))['item']   # the parts go to the subtask
    assert len(json.loads(item(sub['id'])['segments'])) == 2 and item(restored['id'])['segments'] == ''


def test_fill_counts_the_weeks_of_each_part_as_the_effort_engine_does():
    from worpt.fill import year_fractions
    leaf = dict(start_year=1, start_week=1, end_year=2, end_week=2, segments=json.dumps([[[1, 1], [1, 4]], [[2, 1], [2, 2]]]))
    assert np.allclose(year_fractions([leaf], 2)[0], [2 / 3, 1 / 3])
    assert np.allclose(year_fractions([dict(leaf, segments='')], 2)[0], [52 / 54, 2 / 54])           # one stretch, start to end
