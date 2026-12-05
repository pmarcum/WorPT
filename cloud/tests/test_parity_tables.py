"""Parity of the LaTeX tables with the Google Sheet version (Code.gs, Jan 2025).

Each folder in fixtures/ with a proposal.json holds a real proposal (names, IDs, narratives and task
text replaced by placeholders) and, in expected/, the tables the Sheet version made from it. The new
generators must reproduce those tables line for line, except for the differences listed in
known_differences.json, each with its reason. Run `python3 tests/test_parity_tables.py` for a report.

The comparison fills the Sheet version's own templates, kept in fixtures/sheet_templates/, so it checks
every number and word the generators put in; the templates WorPT uses now are checked by tests/test_latex.py.
"""
import difflib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pytest
from worpt.model import Person, Assignment, Item, Proposal, TravelCosts, NonlaborItem
from worpt import tables
from worpt.effort import WEEKS_PER_QUARTER, from_total
from worpt.tables import build, TABLES

FIXTURES = pathlib.Path(__file__).parent / 'fixtures'
SHEET_TEMPLATES = FIXTURES / 'sheet_templates'
CASES = sorted(f.parent for f in FIXTURES.glob('*/proposal.json'))
RENAMED = {'NOTANONschedule': 'isANONschedule'}     # the Sheet's names of tables WorPT has renamed since (expected/ keeps the Sheet's)
SHEET_NAME = {new: old for old, new in RENAMED.items()}


def load(folder):
    d = json.loads((folder / 'proposal.json').read_text())
    members = [Person(p['id'], p['role'], p['us'], p['fte_accuracy'], last=p['last'], first=p['first'], middle=p['middle'],
                      prefix=p['prefix'], suffix=p['suffix'], institution=p['institution'], position=p['position'],
                      bio_summary=p['bio_summary'], task_summary=p['task_summary'], trips=p['trips']) for p in d['team']]
    coll = {m.id: m.collaborator for m in members}
    start = lambda yq: (yq[0], (yq[1] - 1) * WEEKS_PER_QUARTER + 1) if yq else None     # the Sheet's timelines are in quarters:
    end = lambda yq: (yq[0], yq[1] * WEEKS_PER_QUARTER) if yq else None                  # quarter q is weeks 13q-12 to 13q
    goals = [Item(g['title'], children=[Item(t['title'], start=start(t['start']), end=end(t['end']),
             assignments=[Assignment(a['person'], *from_total(a['weeks'], a['unfunded'], coll.get(a['person'], False)), a['lead'])   # the Sheet kept
                          for a in t['assignments']])                                                                             # weeks as all the weeks
             for t in g['tasks']]) for g in d['goals']]
    return Proposal(d['title'], d['program'], d['n_years'], members, goals, [NonlaborItem(n['item'], n['amounts']) for n in d['nonlabor']],
                    TravelCosts(**d['travel']), d['latex_subdir'], rounding=d.get('rounding', 'up'))   # the Sheet version rounded up


def differences(old, new):
    """Changed blocks between two texts, as [old lines, new lines] pairs (trailing spaces ignored)."""
    a, b = [l.rstrip() for l in old.splitlines()], [l.rstrip() for l in new.splitlines()]
    return [[a[i1:i2], b[j1:j2]] for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op != 'equal']


def compare(folder):
    now, tables.TEMPLATE_DIR = tables.TEMPLATE_DIR, SHEET_TEMPLATES
    try: out = build(load(folder), tuple(n for n in TABLES if (SHEET_TEMPLATES / n).is_dir()))   # tables new since have none
    finally: tables.TEMPLATE_DIR = now
    known = json.loads((folder / 'known_differences.json').read_text()) if (folder / 'known_differences.json').exists() else {}
    report = {}
    for f in sorted((folder / 'expected').glob('*.txt')):
        name = RENAMED.get(f.stem, f.stem)
        if name not in TABLES: continue
        named = lambda text: text.replace(f.stem, name)               # a renamed table's name is written in it too
        found = differences(named(f.read_text()), out[name])
        listed = [dict(k, old=[named(l) for l in k['old']], new=[named(l) for l in k['new']]) for k in known.get(f.stem, [])]
        expected = [[k['old'], k['new']] for k in listed]
        report[name] = dict(found=found, unexplained=[d for d in found if d not in expected],
                            missing=[k for k in listed if [k['old'], k['new']] not in found])
    return report


@pytest.mark.parametrize('folder', CASES, ids=[c.name for c in CASES])
def test_tables_match_sheet_version_except_known_differences(folder):
    report = compare(folder)
    assert report, 'no expected tables found'
    for table, r in report.items():
        assert not r['unexplained'], f"{folder.name}/{table}: unexplained differences {r['unexplained'][:3]}"
        assert not r['missing'], f"{folder.name}/{table}: listed differences that no longer occur {r['missing'][:3]}"


if __name__ == '__main__':
    for folder in CASES:
        known = json.loads((folder / 'known_differences.json').read_text()) if (folder / 'known_differences.json').exists() else {}
        for table, r in compare(folder).items():
            n_lines = len((folder / 'expected' / f'{SHEET_NAME.get(table, table)}.txt').read_text().splitlines())
            status = 'identical' if not r['found'] else f"{len(r['found'])} difference(s), {len(r['unexplained'])} unexplained"
            print(f'{folder.name:10} {table:22} {n_lines:4} lines  {status}')
            for k in known.get(SHEET_NAME.get(table, table), []):
                print(f"{'':12}- {k['reason']}")
                for line in k['old']: print(f"{'':14}old: {line[:150]}")
                for line in k['new']: print(f"{'':14}new: {line[:150]}")
            for o, n in r['unexplained']:
                print(f"{'':12}UNEXPLAINED"); [print(f"{'':14}old: {l[:150]}") for l in o]; [print(f"{'':14}new: {l[:150]}") for l in n]
