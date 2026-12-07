"""Each table's description and caption placeholder: originals in latexTableTemplates (table_texts.json and each
pastein.tex), edits by admins for every work plan, kept on the server and never overwritten by a change to the originals;
gooTeX gets them, in the list's order, with the blocks."""
import json
from test_server import Api, KEY, READ, client, team                    # noqa: F401 (fixtures)
from worpt_server import create_app
from worpt.tables import TABLES, caption_span, paste_in, table_texts


def texts(api): return {t['name']: t for t in api.ok('get', '/api/table-texts')['tables']}


def test_the_originals_in_their_order_and_groups(team):
    out = team['bob'].ok('get', '/api/table-texts')                   # anyone signed in may read them
    order = out['order']
    assert order[0] == 'worpt' and sorted(order[1:]) == sorted(TABLES)
    groups = [t['group'] for t in out['tables']]
    assert groups == ['Preamble'] + ['Anonymized'] * 8 + ['Not anonymized'] * 5        # each group together
    anon, named = order[1:9], order[9:]
    assert [n[6:] for n in anon[:4]] == [n[7:] for n in named[:4]]                    # twins side by side
    t = texts(team['bob'])
    assert all(t[n]['description'] for n in order) and t['isANONteamSummaries']['caption'] is None
    assert t['isANONschedule']['caption'].startswith('Resource-loaded project schedule') and t['isANONschedule']['edited'] == {}


def test_only_admins_edit_and_their_edits_reach_every_work_plan_and_gootex(team):
    eve, ann, bob, pid = team['eve'], team['ann'], team['bob'], team['pid']
    for who in (ann, bob): who.no('put', '/api/table-texts/isANONschedule/description', dict(text='Mine'), code='forbidden')
    eve.ok('put', '/api/table-texts/isANONschedule/description', dict(text='  Our   schedule,\n by role. '))
    eve.ok('put', '/api/table-texts/isANONschedule/caption', dict(text='Schedule of \\textbf{this} project, with a printed \\{ brace.'))
    t = texts(bob)['isANONschedule']
    assert t['description'] == 'Our schedule, by role.' and t['caption'].startswith('Schedule of')
    assert set(t['edited']) == {'description', 'caption'} and t['edited']['caption']['by'] == 'eve@x.org' and not t['edited']['caption']['original_changed']
    one = ann.ok('get', f'/api/proposals/{pid}/tables/isANONschedule')
    assert '\\caption{Schedule of \\textbf{this} project' in one['block']
    r = Api(ann.c, '', key=READ).c.get(f'/api/proposals/{pid}/tables?files=1', headers={'X-WorPT-Credential': READ})
    raw, every = r.get_data(as_text=True), r.get_json()
    assert every['descriptions']['isANONschedule'] == 'Our schedule, by role.' and every['groups']['NOTANONhst'] == 'Not anonymized'
    assert '\\caption{Schedule of' in every['blocks']['isANONschedule']
    assert every_order(raw, 'blocks') == list(texts(bob)) == bob.ok('get', '/api/table-texts')['order']   # in the list's order


def every_order(raw, key):
    """The keys of one object in a JSON text, in the order they were written (json.loads keeps it)."""
    return list(json.loads(raw)[key])


def test_a_caption_whose_braces_do_not_pair_is_refused_and_one_without_a_caption_has_none_to_edit(team):
    eve = team['eve']
    for bad in ('Schedule {of the project', 'Schedule} of {the project', ''):
        eve.no('put', '/api/table-texts/isANONschedule/caption', dict(text=bad))
    assert texts(eve)['isANONschedule']['edited'] == {}
    eve.no('put', '/api/table-texts/isANONteamSummaries/caption', dict(text='A caption'), code='invalid')
    eve.no('put', '/api/table-texts/nosuch/description', dict(text='x'), code='unknown_table')


def test_back_to_the_original_and_the_same_text_as_the_original(team):
    eve = team['eve']
    original = texts(eve)['isANONfte']['description']
    eve.ok('put', '/api/table-texts/isANONfte/description', dict(text='Edited'))
    eve.ok('delete', '/api/table-texts/isANONfte/description')
    assert texts(eve)['isANONfte'] == dict(texts(eve)['isANONfte'], description=original, edited={})
    eve.ok('put', '/api/table-texts/isANONfte/description', dict(text='Edited'))
    eve.ok('put', '/api/table-texts/isANONfte/description', dict(text=original))         # the original again: no edit kept
    assert texts(eve)['isANONfte']['edited'] == {}


def test_edits_outlast_a_restart_and_say_when_the_original_changed_since(tmp_path):
    import sqlite3
    db = tmp_path / 'w.db'
    eve = Api(create_app(str(db), KEY, READ).test_client(), 'eve@x.org', 'admin')
    eve.ok('put', '/api/table-texts/NOTANONtasks/description', dict(text='Kept through updates'))
    with sqlite3.connect(db) as c: c.execute("UPDATE table_texts SET original = 'an older original'")   # as if the original changed
    eve = Api(create_app(str(db), KEY, READ).test_client(), 'eve@x.org', 'admin')
    t = texts(eve)['NOTANONtasks']
    assert t['description'] == 'Kept through updates' and t['edited']['description']['original_changed']
    assert t['edited']['description']['original'].startswith('Tasks under their categories')


def test_each_caption_is_found_whole_and_putting_it_back_changes_nothing():
    o = table_texts()
    for n in TABLES:
        block, cap = paste_in(n), o['captions'][n]
        if cap is None: assert caption_span(block) is None or n in ('isANONteamSummaries', 'NOTANONteamSummaries', 'isANONpapers'); continue
        assert paste_in(n, cap) == block and block.count('\\caption{' + cap + '}') == 1
