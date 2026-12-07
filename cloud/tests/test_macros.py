"""A work plan's macros box: its proposal's own LaTeX commands, for the table previews only. Part of the plan (anyone who
may change it can, Undo takes it back, snapshots keep it); up to MACROS_LIMIT characters, refused whole beyond."""
from test_server import Api, READ, client, freeze, team                 # noqa: F401 (fixtures)
from worpt.store import MACROS_LIMIT


def plan(api, pid): return api.ok('get', f'/api/proposals/{pid}')['proposal']


def save(api, pid, text, **kw):
    return getattr(api, kw.pop('how', 'ok'))('patch', f'/api/proposals/{pid}', dict(version=plan(api, pid)['version'], macros=text), **kw)


def test_saved_undone_and_kept_by_a_snapshot(team):
    ann, bob, pid = team['ann'], team['bob'], team['pid']
    assert plan(ann, pid)['macros'] == ''
    save(bob, pid, '\\newcommand\\survey{Roman HLWAS}')
    assert plan(ann, pid)['macros'] == '\\newcommand\\survey{Roman HLWAS}'
    assert bob.ok('get', f'/api/proposals/{pid}')['you']['undo'] == 'changing the macros for the previews'
    bob.ok('post', f'/api/proposals/{pid}/undo')
    assert plan(ann, pid)['macros'] == ''
    save(ann, pid, '\\newcommand\\survey{Roman HLWAS}')
    sid = ann.ok('post', f'/api/proposals/{pid}/snapshots', dict(name='with macros'))['snapshot']['id']
    save(ann, pid, '')
    ann.ok('post', f'/api/snapshots/{sid}/restore')
    assert plan(ann, pid)['macros'] == '\\newcommand\\survey{Roman HLWAS}'


def test_too_long_is_refused_whole_and_frozen_or_outsiders_cannot(team):
    ann, pid = team['ann'], team['pid']
    save(ann, pid, 'x' * MACROS_LIMIT)
    out = save(ann, pid, 'y' * (MACROS_LIMIT + 1), how='no', code='invalid')
    assert '20,000' in out['message'] and plan(ann, pid)['macros'] == 'x' * MACROS_LIMIT
    team['dan'].no('patch', f'/api/proposals/{pid}', dict(version=1, macros='a'), code='not_found')
    freeze(ann, pid)
    save(ann, pid, 'z', how='no')
