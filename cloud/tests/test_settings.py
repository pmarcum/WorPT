"""The settings guide (Tables tab, gooTeX): every setting at the top of every table's LaTeX is described in
latexTableTemplates/table_settings.json, so the guide cannot fall behind a table; nothing described is gone; the
defaults shown are the tables' own; gooTeX's files reply carries it in the list's order."""
import json, re
from test_server import Api, READ, client, team                         # noqa: F401 (fixtures)
from worpt import tables as T

GUIDE = json.loads((T.TEMPLATE_DIR / 'table_settings.json').read_text())


def test_every_setting_of_every_table_is_described_and_nothing_described_is_gone():
    seen, missing = set(), []
    for n in T.TABLES:
        for s, line, default in T.template_settings(n):
            if s in GUIDE['internal']: continue
            d = GUIDE['tables'].get(n, {}).get(s) or GUIDE['settings'].get(s)
            if not d: missing.append((n, s))
            seen.add(s); seen.add((n, s))
    assert not missing, f'describe these in table_settings.json: {missing}'
    assert not [s for s in GUIDE['settings'] if s not in seen], 'described, but in no table any more'
    assert not [(n, s) for n, d in GUIDE['tables'].items() for s in d if (n, s) not in seen]


def test_each_entry_is_complete_and_the_preamble_ones_are_worpt_commands():
    sty = (T.TEMPLATE_DIR / 'worpt.sty').read_text()
    out = T.table_settings()
    assert set(out) == set(T.TABLES) | {'worpt'}
    for n, lst in out.items():
        for x in lst:
            assert x['about'].strip() and x['group'] in GUIDE['groups'] and x['where'] == ('preamble' if n == 'worpt' else 'block'), (n, x)
            assert x['choices'] is None or (isinstance(x['choices'], list) and (x['default'] in x['choices'] or x['default'] == "each table's own")), (n, x)   # (\\WorkEffortUnits: none, so each table keeps its own)
    for x in out['worpt']:
        base = x['name'].lstrip('\\')
        assert re.search(r'\\(newcommand\\|newif\\if)' + re.escape(base) + r'\b', sty) or ('\\newcommand\\' + base + '[') in sty, x['name']


def test_the_defaults_shown_are_the_tables_own():
    s = (T.TEMPLATE_DIR / 'isANONtasks' / 'main.tex').read_text()
    x = next(x for x in T.table_settings()['isANONtasks'] if x['name'] == '\\SpaceBetweenRows')
    assert x['line'] in s and x['default'] == re.search(r'\\def\\SpaceBetweenRows\{([^}]*)\}', s)[1]


def test_gootex_gets_the_guide_in_the_lists_order_and_its_digest_follows_it(team, monkeypatch):
    ann, pid = team['ann'], team['pid']
    get = lambda: Api(ann.c, '', key=READ).c.get(f'/api/proposals/{pid}/tables?files=1', headers={'X-WorPT-Credential': READ})
    r = get(); raw, out = r.get_data(as_text=True), r.get_json()
    assert list(json.loads(raw)['settings']) == list(json.loads(raw)['blocks'])
    assert out['settings']['worpt'][0]['where'] == 'preamble' and out['settings']['isANONpapers'] == []
    assert {k for x in out['settings']['isANONtasks'] for k in x} == {'name', 'line', 'default', 'choices', 'about', 'where', 'group'}
    real = T.table_settings
    monkeypatch.setattr('worpt_server.table_settings', lambda: dict(real(), isANONpapers=[dict(name='\\X', line='\\def\\X{}', default='', choices=None,
                                                                                               about='x', where='block', group='Other')]))
    assert get().get_json()['digest'] != out['digest']


def test_the_dashboard_gets_a_tables_settings_with_it(team):
    ann, pid = team['ann'], team['pid']
    assert ann.ok('get', f'/api/proposals/{pid}/tables/isANONfte')['settings'][0]['where'] == 'block'
    assert ann.ok('get', f'/api/proposals/{pid}/tables/worpt')['settings'][0]['where'] == 'preamble'


def test_a_groups_settings_come_together_in_the_guides_order():
    """gooTeX draws a group heading each time the group changes, so a group must not be split."""
    order = GUIDE['groups']
    for n, lst in T.table_settings().items():
        groups = [x['group'] for x in lst]
        runs = [g for k, g in enumerate(groups) if k == 0 or groups[k - 1] != g]
        assert len(runs) == len(set(runs)) and runs == sorted(runs, key=order.index), (n, runs)
