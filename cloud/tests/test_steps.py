"""Marking a work plan's tables as reviewed (the last step on the dashboard's Next step list): anyone on the team, as the
plan is now; not a change to the plan itself, so not undone; any later change means the tables are not reviewed any more."""
from test_server import Api, READ, client, freeze, team                 # noqa: F401 (fixtures)


def plan(api, pid): return api.ok('get', f'/api/proposals/{pid}')


def test_marked_as_the_plan_is_now_and_a_later_change_unmarks_it(team):
    ann, bob, pid = team['ann'], team['bob'], team['pid']
    before = plan(ann, pid)
    out = bob.ok('post', f'/api/proposals/{pid}/tables-reviewed')
    p = plan(ann, pid)
    assert out['reviewed_change'] == p['last_change'] == before['last_change'] and p['proposal']['reviewed_by'] == 'bob@x.org'
    assert p['proposal']['reviewed_at'] and p['you']['undo'] == before['you']['undo'] and p['proposal']['version'] == before['proposal']['version']
    ann.ok('post', f'/api/proposals/{pid}/items', dict(title='One more'))
    p = plan(ann, pid)
    assert p['last_change'] > p['proposal']['reviewed_change']                   # not reviewed any more
    ann.ok('post', f'/api/proposals/{pid}/undo')                                 # undo takes back the item, not the marking
    assert plan(ann, pid)['proposal']['reviewed_by'] == 'bob@x.org'


def test_a_frozen_plan_can_be_marked_but_not_by_outsiders_or_gootex(team):
    ann, pid = team['ann'], team['pid']
    freeze(ann, pid)
    ann.ok('post', f'/api/proposals/{pid}/tables-reviewed')
    team['dan'].no('post', f'/api/proposals/{pid}/tables-reviewed', code='not_found')
    r = ann.c.post(f'/api/proposals/{pid}/tables-reviewed', headers={'X-WorPT-Credential': READ, 'X-WorPT-User': 'ann@x.org'})
    assert r.get_json()['status'] == 'error'
