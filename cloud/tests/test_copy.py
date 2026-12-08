"""Copying a work plan: a new plan with everything in it (settings and macros, team, tasks and timelines with their parts,
everyone's weeks and ? boxes, the budget), not its snapshots, Undo steps, frozen state or tables-reviewed mark. Anyone who
can see the plan may copy it; whoever copies it may edit the copy. The two are separate from then on."""
import json
from test_server import Api, READ, client, freeze, team, timed             # noqa: F401 (fixtures)


def full(api, pid): return api.ok('get', f'/api/proposals/{pid}')


def shape(d):
    """What a plan holds, without its own numbers and dates."""
    title = {i['id']: i['title'] for i in d['items']}
    role = {m['id']: m['role'] for m in d['members']}
    return dict(
        settings={k: d['proposal'][k] for k in ('program', 'n_years', 'rounding', 'travel', 'macros')},
        members=sorted((m['person_id'], m['role'], m['tag'], m['targets'], m['bio_summary'], m['trips']) for m in d['members']),
        items=sorted((i['title'], title.get(i['parent_id']) or '', i['position'], i['start_year'], i['start_week'], i['end_year'], i['end_week'], i['segments'],
                      i['description']) for i in d['items']),
        work=sorted((title[a['item_id']], role.get(a['member_id']) or '', a['is_team'], a['is_lead'], a['weeks'], a['unfunded'], a['fill']) for a in d['assignments']),
        budget=sorted((r['item'], r['amounts']) for r in d['nonlabor']))


def test_everything_comes_along_and_the_copy_is_separate(team):
    ann, bob, pid, m = team['ann'], team['bob'], team['pid'], team['bob_m']
    t = timed(ann, team['task'])
    ann.ok('patch', f"/api/items/{t['id']}", dict(version=t['version'], segments=[[[1, 1], [1, 4]], [[2, 1], [2, 4]]], description='Yearly'))
    ann.ok('post', f"/api/items/{t['id']}/assignments", dict(member_id=m['id'], weeks=6, is_lead=True))
    ann.ok('post', f"/api/items/{t['id']}/assignments", dict(is_team=True, fill='?2-4'))
    ann.ok('post', f'/api/proposals/{pid}/nonlabor', dict(item='Publications', amounts=[1000, 0, 500]))
    ann.ok('patch', f"/api/members/{m['id']}", dict(version=full(ann, pid)['members'][1]['version'], tag='FM', targets=[0.1, 0.1, 0]))
    v = full(ann, pid)['proposal']['version']
    ann.ok('patch', f'/api/proposals/{pid}', dict(version=v, macros='\\newcommand\\survey{x}', rounding='up'))
    ann.ok('post', f'/api/proposals/{pid}/tables-reviewed')
    before = full(ann, pid)
    copy = bob.ok('post', f'/api/proposals/{pid}/copy', dict(title='  Resubmission  '))['proposal']   # bob: on the team, not an editor
    c = full(bob, copy['id'])
    assert copy['id'] != pid and c['proposal']['title'] == 'Resubmission' and shape(c) == shape(before)
    assert c['proposal']['reviewed_by'] is None and not c['proposal']['frozen_at'] and c['you']['undo'] is None
    snaps = bob.ok('get', f"/api/proposals/{copy['id']}/snapshots")['snapshots']                   # its own: the copy, and the day's first
    assert 'Copied from "Test Proposal"' in [x['name'] for x in snaps] and all(x['at'] >= copy['created_at'] for x in snaps)
    assert {m['person_id']: m['is_lead'] for m in c['members']} == {team['people']['ann']['id']: 1, team['people']['bob']['id']: 1}   # bob may edit the copy
    bob.ok('post', f"/api/proposals/{copy['id']}/items", dict(title='Only in the copy'))
    assert shape(full(ann, pid)) == shape(before)                                    # the original is untouched
    assert [p['id'] for p in bob.ok('get', '/api/proposals')['proposals']].count(copy['id']) == 1


def test_who_may_copy_and_a_frozen_plan(team):
    ann, pid = team['ann'], team['pid']
    team['dan'].no('post', f'/api/proposals/{pid}/copy', dict(title='Mine'), code='not_found')      # can't see it
    ann.no('post', f'/api/proposals/{pid}/copy', dict(title='  '), code='missing')
    freeze(ann, pid)
    c = team['eve'].ok('post', f'/api/proposals/{pid}/copy', dict(title='Next round'))['proposal']    # an admin; a frozen plan
    assert not c['frozen_at'] and len(full(team['eve'], c['id'])['members']) == 2


def test_the_reviewed_mark_can_be_taken_back(team):
    ann, bob, pid = team['ann'], team['bob'], team['pid']
    ann.ok('post', f'/api/proposals/{pid}/tables-reviewed')
    bob.ok('delete', f'/api/proposals/{pid}/tables-reviewed')
    assert full(ann, pid)['proposal']['reviewed_by'] is None
    team['dan'].no('delete', f'/api/proposals/{pid}/tables-reviewed', code='not_found')
