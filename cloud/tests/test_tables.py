"""Tests for the LaTeX table generators: one test per deliberate correction, plus subtasks and helpers."""
import pathlib, re, sys
from decimal import Decimal
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from worpt.model import Person, Assignment, Item, Proposal, TravelCosts, NonlaborItem
from worpt import tables
from worpt.tables import build, jrep, jsub, fixed, dollars, general, team_order, TABLES
from test_parity_tables import SHEET_TEMPLATES


def person(pid, role, last, us=True, trips=(), other_months=()):
    return Person(pid, role, us, last=last, first=last[0], institution='Inst', position='scientist', trips=[list(t) for t in trips],
                  other_months=list(other_months))


def proposal(goals, members=None, n_years=1, **kw):
    members = members or [person('a', 'PI', 'Alpha'), person('b', 'co-I(1)', 'Beta'), person('c', 'coll(1)', 'Gamma')]
    return Proposal('T', 'NASA', n_years, members, goals, **kw)


def task(title, people, start=(1, 1), end=(1, 4)):
    return Item(title, start=start, end=end, assignments=[Assignment(p, w, u, k == 0) for k, (p, w, u) in enumerate(people)])


# ------------------------------------------------ helpers behave like JavaScript
def test_js_replace_semantics():
    assert jrep('x [A] [A]', '[A]', 'y') == 'x y [A]'                  # first occurrence only
    assert jrep('[A]', '[A]', 'cost $$5') == 'cost $5'                  # $$ means $
    assert jrep('[A]', '[A]', '$\\sim$15') == '$\\sim$15'               # ordinary LaTeX dollars untouched
    assert jsub('a[B]b[B]', r'\[B\]', '1') == 'a1b1'


def test_number_formats():
    assert fixed(0.125, 2) == '0.13' and fixed(0.0, 2) == '0.00'       # JavaScript toFixed rounds halves up
    assert dollars(2843) == '2,845' and dollars(18724.6) == '18,725'
    assert general(2.0) == '2' and general(1.2) == '1.2'


def test_every_table_builds_without_leftover_placeholders():
    out = build(proposal([Item('Goal', children=[task('T1', [('a', 4, 0), ('b', 2, 0)])])],
                         nonlabor=[NonlaborItem('Equipment', [500])], travel=TravelCosts([700, 1750, 0], [264, 320, 0], [500, 800, 0], [60, 100, 0], [5, 5])))
    for name in TABLES:
        assert not re.search(r'\[(INSERT|START|END)[A-Z]*\]', out[name]), name


# ------------------------------------------------ deliberate corrections
def test_fix1_nonlabor_domestic_travel_is_the_years_total():
    members = [person('a', 'PI', 'Alpha', trips=[(3, 0)])]
    tc = TravelCosts([700, 1750, 0], [264, 320, 0], [500, 800, 0], [60, 100, 0], [5, 5])   # one domestic trip = $2,820
    out = build(proposal([Item('G', children=[task('t', [('a', 4, 0)])])], members, travel=tc), ['isANONnonlabor'])
    assert '8,460' in out['isANONnonlabor'] and '2,820' not in out['isANONnonlabor']


def test_fix2_team_weeks_count_each_unnamed_member(monkeypatch):
    """In the Sheet version's schedule, which lists each task's assignments as "id weeks"."""
    monkeypatch.setattr(tables, 'TEMPLATE_DIR', SHEET_TEMPLATES)
    m = [person('a', 'PI', 'Alpha'), person('b', 'co-I(1)', 'Beta'), person('c', 'co-I(2)', 'Gamma'), person('d', 'co-I(3)', 'Delta')]
    out = build(proposal([Item('G', children=[task('t', [('a', 4, 0), ('team', 2, 0)])])], m), ['isANONschedule'])
    assert re.search(r'\{T\}[^\n]*?6|T[^\n]{0,40}\b6\b', out['isANONschedule'])          # 3 unnamed people x 2 weeks


def test_fix3_hst_falls_back_to_the_pis_full_name():
    out = build(proposal([Item('G', children=[task('t', [('a', 4, 0)])])]), ['NOTANONhst'])['NOTANONhst']
    assert '\\def\\SciencePIname{A  Alpha}' in out and '\\def\\AdminPIname{A  Alpha}' in out


def test_fix4_trip_caption_singular_and_within_grant_years():
    m = [person('a', 'PI', 'Alpha', trips=[(1, 0), (5, 0)])]
    out = build(proposal([Item('G', children=[task('t', [('a', 4, 0)])])], m, n_years=1), ['isANONtravel'])['isANONtravel']
    line = [l for l in out.splitlines() if 'domestic trip' in l][0]
    assert '1 domestic trip;' in line or '1 domestic trip ' in line or line.count('1 domestic trip') == 1 and '1 domestic trips' not in line


def test_anonymous_tasks_show_team_alone_when_the_team_is_on_a_task():
    """As in the named task list: "team" (everyone not named on the task) already covers the named experts, so the cell
    says just "team", not "co-I(1), team" (decided Dec 3, 2026). A task without "team" lists its roles as before."""
    out = build(proposal([Item('G', children=[task('t', [('a', 4, 0), ('b', 2, 0), ('team', 1, 0)]), task('u', [('a', 4, 0), ('b', 2, 0)])])]),
                ['isANONtasks'])['isANONtasks']
    assert 'co-I(1), team' not in out and re.search(r'& team\\\\', out) and re.search(r'& co-I\(1\)\\\\', out), out


def test_named_tasks_show_team_alone_when_the_team_is_on_a_task():
    """In the named task list, "team" (everyone not named on the task) already covers the named experts: the cell says
    just "team", not "Alpha, Beta, team". A task without "team" lists its people as before."""
    out = build(proposal([Item('G', children=[task('t', [('a', 4, 0), ('b', 2, 0), ('team', 1, 0)]), task('u', [('a', 4, 0), ('b', 2, 0)])])]),
                ['NOTANONtasks'])['NOTANONtasks']
    cells = re.findall(r'\\TaskTitleFormat\{[^}]*\}\{[^}]*\} & ([^&]*) & ([^\\]*)\\\\', out)
    assert [c[1].strip() for c in cells] == ['team', 'Beta'], cells


def test_fix6_negligible_unfunded_effort_gets_the_minor_row():
    out = build(proposal([Item('G', children=[task('t', [('a', 4, 0), ('c', 0.5, 0)])])]), ['NOTANONfte'])['NOTANONfte']   # 0.01 FTE
    unfunded = out.split('{\\FteUnfundedBannerText}')[1].split('{\\FteBothBannerText}')[0]
    assert 'Gamma' in unfunded and 'minor' in unfunded


# ------------------------------------------------ subtasks
def test_subtasks_appear_with_dotted_labels_and_parent_rolls_up():
    parent = Item('Parent task', children=[task('Sub one', [('a', 4, 0)], (1, 1), (1, 2)), task('Sub two', [('b', 2, 0)], (1, 3), (1, 4))])
    out = build(proposal([Item('Goal', children=[parent])]), ['NOTANONtasks', 'isANONtasks', 'isANONschedule'])
    for name in ('NOTANONtasks', 'isANONtasks', 'isANONschedule'):
        assert 'A1.1' in out[name] and 'A1.2' in out[name] and 'Parent task' in out[name], name
    sched = out['isANONschedule']
    parent_row = sched.split('{Parent task}')[1].split('% begin task')[0]
    assert '{' + fixed(6 / 52, 2) + '}' in parent_row and 'Mark{' not in parent_row        # rolled-up FTE, no people of its own


# ------------------------------------------------ the schedule's team columns
def team_rows(tex):
    """For each task row of a schedule: its label and its team cells (lead, funded, unfunded or none), in team order."""
    marks = dict(TeamLeadColor='lead', TeamFundedColor='funded', TeamUnfundedColor='unfunded')   # (the unfunded mark is an open box)
    out = {}
    for row in tex.split('% begin task')[1:]:
        label = re.search(r'\\(?:Sub)?[tT]askTitleLabel\{([^}]*)\}', row).group(1)
        cells = row.split('% timeline for this task')[1].split('% who leads it')[0]
        out[label] = [marks[m] if m else 'none' for m in re.findall(r'(?:\\Team(?:Open)?Mark\{\\(\w+)\}|\{\}) &', cells)]
    return out


def test_schedule_marks_who_leads_and_who_works_on_each_task():
    m = [person('a', 'PI', 'Alpha'), person('b', 'co-I(1)', 'Beta'), person('c', 'coll(1)', 'Gamma'),
         person('d', 'coll(2)', 'Delta', us=False), person('e', 'co-I(2)', 'Epsilon')]
    goals = [Item('G', children=[task('t1', [('b', 4, 0), ('a', 1, 1), ('c', 1, 0)]),     # lead; some of a's weeks unfunded; c a collaborator
                                 task('t2', [('a', 3, 0), ('team', 1, 0)]),                 # team: everyone not named
                                 task('t3', [('d', 2, 0), ('e', 1, 0)])])]                  # an international lead
    tex = build(proposal(goals, m), ['isANONschedule'])['isANONschedule']
    order = re.findall(r'\\rotatebox\{90\}\{\\(\w+Team)\{([^}]*)\}\}', tex)          # the column labels
    labels = dict((pid, kind) for kind, pid in order)
    assert labels == dict(a='FundedUsTeam', b='FundedUsTeam', c='UnfundedUsTeam', d='InternationalTeam', e='FundedUsTeam')
    ids = [pid for _, pid in order]
    rows = {k: dict(zip(ids, v)) for k, v in team_rows(tex).items()}
    assert rows['A1'] == dict(a='unfunded', b='lead', c='unfunded', d='none', e='none')
    assert rows['A2'] == dict(a='lead', b='funded', c='unfunded', d='unfunded', e='funded')
    assert rows['A3'] == dict(a='none', b='none', c='none', d='lead', e='funded')


def test_schedule_foot_gives_each_members_funded_and_unfunded_fte():
    m = [person('a', 'PI', 'Alpha'), person('c', 'coll(1)', 'Gamma')]
    tex = build(proposal([Item('G', children=[task('t', [('a', 13, 13), ('c', 52, 0)])])], m), ['isANONschedule'])['isANONschedule']
    funded = tex.split('\\TeamFundedFteLabel')[-1].split('\\\\')[0]          # the foot rows (the labels are defined above them too)
    unfunded = tex.split('\\TeamUnfundedFteLabel')[-1].split('\\\\')[0]
    ids = re.findall(r'\\rotatebox\{90\}\{\\\w+Team\{([^}]*)\}\}', tex)
    values = lambda part: dict(zip(ids, re.findall(r'\\Team(?:Funded|Unfunded|Zero)FteFormat\{\\WorkEffortValue\{([^}]*)\}\{([^}]*)\}\}', part)))
    assert values(funded) == dict(a=('3.0', '0.25'), c=('0.0', '0.00')) and values(unfunded) == dict(a=('3.0', '0.25'), c=('12.0', '1.00'))   # months, FTE
    assert '\\FteGrandTotalFormat{\\WorkEffortValue{3.0}{0.25}}' in funded and '\\FteGrandTotalFormat{\\WorkEffortValue{15.0}{1.25}}' in unfunded   # the totals
    assert '\\TeamZeroFteFormat{\\WorkEffortValue{0.0}{0.00}}' in funded


def test_schedule_sets_tasks_with_subtasks_apart():
    """A task with subtasks: light blue timeline over its subtasks' span and its FTE (theirs added up) in italics; its
    subtasks indented, with their own FTE as a task's; a category's row gives its FTE (its tasks added up), in bold. Each
    in months too (FTE x 12, to one decimal), for the units switch."""
    both = lambda weeks: '\\WorkEffortValue{' + str(tables.months_of(weeks / 52)) + '}{' + fixed(weeks / 52, 2) + '}'
    parent = Item('Parent task', children=[task('Sub one', [('a', 4, 0)], (1, 1), (1, 10)), task('Sub two', [('b', 2, 0)], (1, 20), (1, 30))])
    tex = build(proposal([Item('Goal', children=[parent, task('Alone', [('a', 1, 0)], (1, 40), (1, 44))])]), ['isANONschedule'])['isANONschedule']
    rows = {re.search(r'\{(A[\d.]*)\}', r).group(1): r for r in tex.split('% begin task')[1:]}
    timeline = lambda r: re.findall(r'WorPTcellcolor\{\\(\w+)\}', r)
    assert timeline(rows['A1']) and set(timeline(rows['A1'])) == {'ParentTimelineColor'} and '\\FteRolledUpFormat{' + both(6) + '}' in rows['A1']
    for sub, weeks in (('A1.1', 4), ('A1.2', 2)):
        assert '\\SubtaskTitleLabel{' + sub + '}' in rows[sub] and set(timeline(rows[sub])) == {'TimelineColor'}
        assert '\\FteTotalFormat{' + both(weeks) + '}' in rows[sub]
    assert '\\TaskTitleLabel{A2}' in rows['A2'] and '\\FteTotalFormat{' + both(1) + '}' in rows['A2']
    assert [len(timeline(rows[k])) for k in ('A1.1', 'A1.2', 'A1')] == [3, 3, 7]    # months 1-3 and 5-7; the parent spans 1-7
    category = tex.split('\\TaskCategoryLabel{A}')[1].split('% begin task')[0]
    assert '\\FteCategoryFormat{' + both(7) + '}' in category


def test_team_order_by_kind_of_role_then_last_name():
    """PI, Admin PI, Science PI, co-Is, postdocs, grad students, undergrads, anyone with another role, collaborators."""
    m = [person('c2', 'coll(2)', 'Able'), person('u1', 'ust(1)', 'Young'), person('o', 'Consultant', 'Baker'), person('s', 'Sci-PI', 'Zed'),
         person('g1', 'gst(1)', 'Moss'), person('a', 'Admin-PI', 'Yu'), person('c1', 'co-I(2)', 'Cole'), person('p1', 'pd(1)', 'Abel'),
         person('c0', 'co-I(1)', 'Adams'), person('pi', 'PI', 'Zimmer'), person('k1', 'coll(1)', 'Aaron')]
    assert [x.id for x in team_order(m)] == ['pi', 'a', 's', 'c0', 'c1', 'p1', 'g1', 'u1', 'o', 'k1', 'c2']


# ------------------------------------------------ the work-effort table (NASA's Table of Work Effort)
def test_work_effort_months_come_from_the_ftes_and_add_up():
    """Funded = funded FTE x 12, Not Funded = unfunded FTE x 12, to one decimal, and Total their sum as shown; the Sum
    columns add each person's years and the bottom row the team, using the months as shown; no months at all is
    \\ZeroMonths; roles as NASA names them, with WorPT's numbers; the team in the tables' order. Months typed in for
    other funded projects (an older plan's) are not shown."""
    members = [person('c', 'coll(1)', 'Gamma', us=False, other_months=[0.25]), person('b', 'co-I(1)', 'Beta'),
               person('a', 'PI', 'Alpha', other_months=[1, 2])]
    goals = [Item('Goal', children=[task('T1', [('a', 26, 0), ('b', 0, 13), ('c', 5.2, 0)], start=(1, 1), end=(1, 52))])]
    t = build(proposal(goals, members, n_years=2), ['NOTANONworkEffort'])['NOTANONworkEffort']
    rows = {m.group(1): m.group(2) for m in re.finditer(r'\\NameFormat\{\\WorPTunlessMeasuring\{[A-Z] +(\w+)\}\} & \\RoleFormat\{([^}]*)\}', t)}
    assert list(rows) == ['Alpha', 'Beta', 'Gamma'] and rows == {'Alpha': 'PI', 'Beta': 'Co-I 1', 'Gamma': 'collab 1'}
    cells = lambda who, k=0: [v[k] for v in re.findall(r'\\MonthsFormat\{\\WorkEffortValue\{([^}]*)\}\{([^}]*)\}\}', next(l for l in t.splitlines() if who in l))]
    z = '\\ZeroMonths'
    assert cells('Alpha') == ['6.0', z, '6.0', z, z, z, '6.0', z, '6.0']             # year 1, year 2, sum: Funded, Not Funded, Total
    assert cells('Beta') == [z, '3.0', '3.0', z, z, z, z, '3.0', '3.0']              # wholly unfunded
    assert cells('Gamma') == [z, '1.2', '1.2', z, z, z, z, '1.2', '1.2']             # a collaborator: never funded
    sums = lambda k: [v[k] for v in re.findall(r'\\WorkEffortSumCell\{\\WorkEffortValue\{([^}]*)\}\{([^}]*)\}\}', t)]
    assert sums(0) == ['6.0', '4.2', '10.2', z, z, z, '6.0', '4.2', '10.2']
    # the same cells in FTE: the FTE tables' numbers, Total their sum; the sums add the FTEs shown (a person's Sum: FTE-years)
    f = '\\ZeroFTE'
    assert cells('Alpha', 1) == ['0.50', f, '0.50', f, f, f, '0.50', f, '0.50']
    assert cells('Beta', 1) == [f, '0.25', '0.25', f, f, f, f, '0.25', '0.25']
    assert cells('Gamma', 1) == [f, '0.10', '0.10', f, f, f, f, '0.10', '0.10']
    assert sums(1) == ['0.50', '0.35', '0.85', f, f, f, '0.50', '0.35', '0.85']
    assert '\\def\\WidestNumber{\\WorkEffortValue{10.2}{0.50}}' in t
    assert '\\SubheadFont\\FundedLabel & \\SubheadFont\\NotFundedLabel & \\SubheadFont\\TotalLabel' in t and 'ThisProject' not in t
    spec = next(l for l in t.splitlines() if l.startswith('|>{\\columncolor'))                      # the year columns, shaded
    assert [spec.count(c) for c in ('OddYearColor', 'EvenYearColor', 'SumColor')] == [3, 3, 3] and '[INSERT' not in t
    assert spec.count('!{\\TotalRule}') == 3                                     # the gray line before each Total


def test_work_effort_total_is_the_sum_shown():
    """A Total adds up the two numbers printed beside it, even where rounding all the effort at once would differ."""
    members = [person('a', 'PI', 'Alpha')]
    goals = [Item('Goal', children=[task('T1', [('a', 5.5, 5.5)], start=(1, 1), end=(1, 52))])]
    t = build(proposal(goals, members, n_years=1), ['NOTANONworkEffort'])['NOTANONworkEffort']
    for k in (0, 1):
        f, u, tot = [Decimal(v[k]) for v in re.findall(r'\\MonthsFormat\{\\WorkEffortValue\{([^}]*)\}\{([^}]*)\}\}', next(l for l in t.splitlines() if 'Alpha' in l))][:3]
        assert f + u == tot and f and u


def test_anonymous_work_effort_has_numbered_roles_and_the_same_months():
    """isANONworkEffort: no names, each row NASA's role name with WorPT's number (Co-I 2, collab 1, Postdoc 1;
    PI and Science PI unnumbered), in the same order and with the same months as NOTANONworkEffort; one column fewer."""
    members = [person('c', 'coll(1)', 'Gamma', us=False), person('b', 'co-I(2)', 'Beta'),
               person('a', 'PI', 'Alpha'), person('s', 'Sci-PI', 'Sigma'), person('p', 'pd(1)', 'Pi')]
    goals = [Item('Goal', children=[task('T1', [('a', 26, 0), ('b', 13, 13), ('c', 5.2, 0), ('s', 4, 0), ('p', 52, 0)],
                                         start=(1, 1), end=(1, 52))])]
    out = build(proposal(goals, members, n_years=2), ['NOTANONworkEffort', 'isANONworkEffort'])
    named, anon = out['NOTANONworkEffort'], out['isANONworkEffort']
    roles = re.findall(r'^\\RoleFormat\{\\WorPTunlessMeasuring\{([^}]*)\}\}', anon, re.M)
    assert roles == ['PI', 'Science PI', 'Co-I 2', 'Postdoc 1', 'collab 1']
    assert not re.search(r'Alpha|Beta|Gamma|Sigma|\\NameFormat|\\NameLabel|INSERTNAME', anon) and '[INSERT' not in anon
    months = lambda t: re.findall(r'\\(?:MonthsFormat|WorkEffortSumCell)\{\\WorkEffortValue\{([^}]*)\}\{([^}]*)\}', t)
    assert months(anon) == months(named) and months(anon)
    assert '\\multicolumn{9}{c|}' in anon and '\\cline{2-10}' in anon and '\\multicolumn{10}{|p{\\WorPTspanWidth}|}' in anon
    assert '\\cline{3-11}' in named and '\\multicolumn{11}{|p{\\WorPTspanWidth}|}' in named


# ------------------------------------------------ team summaries, named and anonymous
def summaries_team():
    pi = Person('PI', 'PI', True, last='Doe', first='Jane', middle='Q.', prefix='Dr.', institution='Lunar Institute',
                bio_summary="will lead Task A1.1 (Photometry), drawing on her 20 years of work with Dr. Roe. She will also support Task A2.1.")
    co = Person('co-I 1', 'co-I(1)', True, last='Roe', first='Rick', prefix='Prof.',
                bio_summary="will lead Task A2.1. He works with Jane Doe's group; his He II maps and the He-3 data are his. He trained himself.")
    gs = Person('gst 1', 'gst(1)', True, last='Poe', first='Pat', bio_summary='Pat Poe will support Task A1.1 at the Lunar Institute.')
    cl = Person('collab 1', 'coll(1)', False, last='Moe', first='Mo', bio_summary='will support Task A2.1; we work with her and her team.')
    return Proposal('T', 'NASA', 1, [cl, gs, co, pi], [Item('Goal', children=[task('T1', [('PI', 4, 0)])])])


def test_anonymous_team_summaries_call_people_by_their_spelled_out_role():
    """Each paragraph starts with the person's role, spelled out and numbered as in the anonymous tables; team members'
    names in the text become their roles, and the gendered pronouns the paragraph's own role (possessive before a noun).
    A capital He inside a sentence, or before an ionization stage or a number, is helium and stays."""
    out = build(summaries_team(), ['isANONteamSummaries'])['isANONteamSummaries']
    paras = re.findall(r'\\LabelFontstyle\{([^}]*)\} (.*?) *(?:\\par|\n\})', out, re.S)
    assert [p[0] for p in paras] == ['The PI', 'Co-I 1', 'Grad student 1', 'Collaborator 1']       # the tables' order
    text = dict(paras)
    assert text['The PI'] == "will lead Task A1.1 (Photometry), drawing on the PI's 20 years of work with Co-I 1. The PI will also support Task A2.1."
    assert text['Co-I 1'] == "will lead Task A2.1. Co-I 1 works with the PI's group; Co-I 1's He II maps and the He-3 data are Co-I 1's. Co-I 1 trained themself."
    assert text['Collaborator 1'] == 'will support Task A2.1; we work with Collaborator 1 and Collaborator 1\'s team.'
    assert not re.search(r'Jane|Doe|Rick|Roe|\b[Ss]he\b|\bher\b|\bhis\b', out)
    assert [tables.anon_label(r) for r in ('PI', 'Sci-PI', 'Admin-PI', 'co-I(2)', 'pd(1)', 'gst(3)', 'ust(1)', 'coll(4)')] == \
        ['The PI', 'The Science PI', 'The Admin-PI', 'Co-I 2', 'Postdoc 1', 'Grad student 3', 'Undergrad 1', 'Collaborator 4']


def test_team_summaries_warn_about_a_repeated_name_and_what_anonymizing_leaves():
    """The named table warns when a summary starts with the person's name (the table already puts it in front); the
    anonymous one when a paragraph still has a team member's first or last name, or institution, after anonymizing."""
    checks = build(summaries_team(), ['NOTANONteamSummaries', 'isANONteamSummaries'])['_checks']
    said = sorted((c.item, c.message) for c in checks if 'summary' in c.message)
    assert said == [('gst 1', 'anonymous team summary still names "Lunar Institute"'),
                    ('gst 1', 'team summary starts with their name, which the table already puts in front of it')]
    named = build(summaries_team(), ['NOTANONteamSummaries'])['NOTANONteamSummaries']
    assert 'Dr. \\NameFontstyle{Jane Q. Doe}, \\NameFontstyle{PI}, will lead Task A1.1' in named


# ------------------------------------------------ planned papers


def test_a_bare_ampersand_percent_or_hash_in_typed_text_is_written_as_latex():
    """Typed text with a bare &, % or # ("Validation & Scaling", "50% of the time") is written \\&, \\%, \\# in every
    table, where it would otherwise start a new column, comment out the rest of the line or break a macro; text already
    written as LaTeX (\\&, $M_\\star$) is left as it is."""
    pi = Person('PI', 'PI', True, last='Doe & Roe', first='Jane', institution='Lab #3 & Co', position='50% PI',
                bio_summary='will lead A1 & A2 (50%), \\& more on $M_\\star$.', task_summary='#1 & #2')
    goals = [Item('Science & Tests', children=[task('Validation & Scaling', [('PI', 4, 0)]), task('Paper 1: Halos & 100% #1', [('PI', 2, 0)])])]
    P = Proposal('T', 'NASA', 1, [pi], goals, nonlabor=[NonlaborItem('Materials & Supplies', [100])])
    out = build(P)
    for name, want in (('isANONschedule', 'Validation \\& Scaling'), ('isANONtasks', 'Science \\& Tests'), ('isANONpapers', '{Halos \\& 100\\% \\#1}'),
                       ('NOTANONteamSummaries', 'will lead A1 \\& A2 (50\\%), \\& more on $M_\\star$.'), ('NOTANONhst', 'Lab \\#3 \\& Co'),
                       ('isANONnonlabor', 'Materials \\& Supplies'), ('NOTANONfte', 'Doe \\& Roe')):
        assert want in out[name], (name, want)
    assert 'Validation & Scaling' not in ''.join(out[n] for n in TABLES)


def papers_plan():
    """Papers spread over a plan out of time order: typed numbers to ignore, a paper with subtasks, two finishing in the
    same quarter, one with no timeline and one with no title."""
    W = lambda y, w: (y, w)
    return [Item('Science', children=[
                task('Paper 7: Late review', [('PI', 2, 0)], start=W(3, 1), end=W(3, 40)),                     # Y3 Q4
                Item('paper:Halos & tails', description='We map halos & tails\n\nwith \\RST.', children=[
                    task('Imaging', [('PI', 2, 0)], start=W(1, 1), end=W(1, 10)), task('Write-up', [('PI', 2, 0)], start=W(1, 20), end=W(2, 3))]),  # Y2 Q1
                task('Paper 1 : Streams', [('PI', 2, 0)], start=W(2, 1), end=W(2, 12)),                       # Y2 Q1, after Halos
                Item('Paper: Undated'),
                task('Paper 2: First', [('PI', 2, 0)], start=W(1, 1), end=W(1, 26)),                          # Y1 Q2
                task('Paper:', [('PI', 1, 0)], start=W(1, 1), end=W(1, 52)),                                  # Y1 Q4, no title
                task('Papers to read', [('PI', 1, 0)])])]


def test_planned_papers_are_numbered_by_when_they_finish():
    """Items titled "Paper: title" (a typed number ignored) are numbered 1, 2 ... by the quarter their timeline ends (a
    task with subtasks: when its last subtask ends), earliest first; the same quarter keeps the plan's order; no
    timeline comes last. Each line has the number, the finish year and quarter, the title and the description."""
    out = build(Proposal('T', 'NASA', 3, [Person('PI', 'PI', True, last='Doe')], papers_plan()))
    lines = re.findall(r'^\\WorPTpaper\{(\d+)\}\{(\d*)\}\{(\d*)\}\{(.*?)\}\{(.*?)\}   % (\S+)$', out['isANONpapers'], re.M | re.S)
    assert lines == [('1', '1', '2', 'First', '', 'A5'), ('2', '1', '4', '', '', 'A6'), ('3', '2', '1', 'Halos \\& tails', 'We map halos \\& tails\n\nwith \\RST.', 'A2'),
                     ('4', '2', '1', 'Streams', '', 'A3'), ('5', '3', '4', 'Late review', '', 'A1'), ('6', '', '', 'Undated', '', 'A4')]
    said = sorted((c.item, c.message) for c in out['_checks'] if 'paper' in c.message.lower())
    assert said == [('A4', 'is a paper with no timeline, so it is listed last in the planned papers, with no finish date'),
                    ('A6', 'is titled "Paper:" with nothing after it, so the paper has no title')]
    none = build(Proposal('T', 'NASA', 1, [Person('PI', 'PI', True, last='Doe')], [Item('Goal')]), ['isANONpapers'])['isANONpapers']
    assert '\\WorPTresetPapers' in none and '\\WorPTpaper{' not in none


def test_every_table_names_a_paper_by_worpts_number():
    """The schedule and task tables print each paper as "\\WorPTpaperTag{N}: title" (worpt.sty: "Paper N: title") with
    WorPT's number, whatever number was typed; a short title starting "Paper:" is numbered the same way. Other items, and
    other items' descriptions, are untouched."""
    goals = papers_plan(); goals[0].children[2].short_title = 'Paper 9: Streams (short)'
    goals[0].description = 'Not a paper: stays in the dashboard'
    out = build(Proposal('T', 'NASA', 3, [Person('PI', 'PI', True, last='Doe')], goals))
    for name in ('isANONschedule', 'isANONtasks', 'NOTANONtasks'):
        t = out[name]
        for want in ('\\WorPTpaperTag{1}: First', '\\WorPTpaperTag{3}: Halos \\& tails', '\\WorPTpaperTag{5}: Late review',
                     '\\WorPTpaperTag{6}: Undated', 'Papers to read'):
            assert want in t, (name, want)
        assert 'Paper 7' not in t and 'Paper 1:' not in t and 'WorPTpaperTag{2}: First' not in t and 'paper:Halos' not in t, name
    assert '\\WorPTpaperTag{4}: Streams (short)' in out['isANONschedule']
    assert not any('stays in the dashboard' in out[n] for n in TABLES)


# ------------------------------------------------ team member tags
def tagged_team():
    import dataclasses
    a, b, b2, c = person('a', 'PI', 'Alpha'), person('b', 'co-I(1)', 'Beta'), person('d', 'co-I(2)', 'Delta'), person('c', 'coll(1)', 'Gamma')
    return [dataclasses.replace(a, tag='FM'), dataclasses.replace(b, tag='SA'), dataclasses.replace(b2, tag='SA'), c]


def test_tags_follow_the_name_or_role_in_the_per_person_tables():
    """A member's tag prints after their name in the named tables, after their role in the anonymous ones (worpt.sty's
    \\WorPTtag gives " (FM)"); someone with no tag is unchanged, and a team with no tags gives exactly the same tables."""
    goals = [Item('G', children=[task('t', [('a', 4, 0), ('b', 2, 0), ('d', 2, 0), ('c', 1, 0)])])]
    out = build(proposal(goals, tagged_team()))
    assert re.search(r'A +Alpha\\WorPTtag\{FM\}', out['NOTANONworkEffort']) and 'Co-I 1\\WorPTtag{SA}' in out['isANONworkEffort']
    assert 'collab 1\\WorPTtag' not in out['isANONworkEffort'] and 'Gamma\\WorPTtag' not in out['NOTANONworkEffort']
    assert '{Co-I 2\\WorPTtag{SA}}' in out['isANONworkEffort'] and '#1{PI}#1{Co-I 1}' in out['NOTANONworkEffort']   # named: the Role column has no tag
    assert re.search(r'A +Alpha\\WorPTtag\{FM\} &', out['NOTANONfte']) and re.search(r'PI\\WorPTtag\{FM\}', out['isANONfte'])
    assert 'Alpha\\WorPTtag{FM}' in out['NOTANONteamSummaries'] and 'Co-I 1\\WorPTtag{SA}' in out['isANONteamSummaries']
    assert 'Alpha\\WorPTtag{FM} \\newline' in out['NOTANONhst']
    plain = build(proposal(goals, [person('a', 'PI', 'Alpha'), person('b', 'co-I(1)', 'Beta'), person('d', 'co-I(2)', 'Delta'), person('c', 'coll(1)', 'Gamma')]))
    assert all(not re.search(r'WorPTtag|WorPTteamTag|WorPTteamChoice', v) for k, v in plain.items() if k != '_checks')


def test_tags_in_the_schedule_and_task_lists_wait_for_the_switch():
    """The schedule and task lists write \\WorPTteamTag{FM}, printed only after \\WorPTteamTagstrue. In the anonymous
    task list, roles merge only with the same tag, so the cell holds both lists and worpt.sty picks one."""
    goals = [Item('G', children=[task('t', [('a', 4, 0), ('b', 2, 0), ('d', 2, 0), ('c', 1, 0)])])]
    out = build(proposal(goals, tagged_team()))
    assert 'PI\\WorPTteamTag{FM}' in out['isANONtasks']
    assert '\\WorPTteamChoice{co-I(1,2), coll(1)}{co-I(1,2)\\WorPTtag{SA}, coll(1)}' in out['isANONtasks']
    assert 'Alpha\\WorPTteamTag{FM}' in out['NOTANONtasks'] and 'Beta\\WorPTteamTag{SA}, Delta\\WorPTteamTag{SA}, Gamma &' not in out['NOTANONtasks']
    assert 'Beta\\WorPTteamTag{SA}, Delta\\WorPTteamTag{SA}, Gamma' in out['NOTANONtasks']
    assert '\\FundedUsTeam{a\\WorPTteamTag{FM}}' in out['isANONschedule'] and '\\UnfundedUsTeam{c}' in out['isANONschedule']


def test_consolidate_merges_only_roles_with_the_same_tag():
    assert tables._consolidate(['co-I(1)', 'co-I(3)', 'co-I(2)']) == 'co-I(1,2,3)'
    assert tables._consolidate(['co-I(1)', 'co-I(3)', 'co-I(2)'], ['FM', 'FM', '']) == 'co-I(1,3)\\WorPTtag{FM}, co-I(2)'


def test_travel_lists_the_trips_per_team_member_in_side_by_side_lists():
    """Rows under the travel costs: role (written co-I 1, with any tag) and its domestic and international trips over the
    grant, for each team member with trips; two lists side by side, three from TRIP_SIDES_FROM people, each list running
    down before the next starts (the first half of the team on the left)."""
    def plan(k, tag=''):
        team = [person('a', 'PI', 'Alpha', trips=[(1, 0)])] + [person(f'p{i}', f'co-I({i})', f'Person{i:02d}', trips=[(2, 1)]) for i in range(1, k)]
        team[1].tag = tag
        return proposal([], team)
    rows = lambda P: re.search(r'BannerFontstyle\{\\TripsBannerText\}\}\\\\\\WorPTkeepWithNext\n(.*?)\n\\WorPTlastLine', build(P, ['isANONtravel'])['isANONtravel'], re.S).group(1).split('\n')
    two = rows(plan(5, 'FM'))
    assert len(two) == 1 + 3 and two[0].count('\\TripsLabelFormat{Role}') == 2 and two[0].endswith('\\WorPTkeptLine')
    assert '\\TripsRoleFormat{PI}' in two[1] and '\\TripsRoleFormat{co-I 3}' in two[1]                 # PI, then co-I 3 opposite it
    assert '\\TripsRoleFormat{co-I 1\\WorPTtag{FM}}' in two[2] and '(' not in two[2].split('TripsRoleFormat')[1].split('}')[0]
    assert two[3].count('\\TripsRoleFormat') == 1                                                      # an odd team: the last right side empty
    three = rows(plan(tables.TRIP_SIDES_FROM))
    assert three[0].count('\\TripsLabelFormat{Role}') == 3 and len(three) == 1 + -(-tables.TRIP_SIDES_FROM // 3)
    assert rows(plan(tables.TRIP_SIDES_FROM - 1))[0].count('\\TripsLabelFormat{Role}') == 2


def test_the_tables_agree_on_months():
    """In months, the FTE tables, the work-effort tables, the schedule's foot and HST give each person and the team the
    same totals: each year's funded and unfunded months (FTE x 12, to one decimal), added up."""
    import test_latex
    P = test_latex.work_effort_plan(3)
    out = build(P, ['isANONfte', 'isANONschedule', 'NOTANONhst', 'isANONworkEffort'])
    months = lambda text: re.findall(r'\\WorkEffortValue\{\{?([^{}]*?)\}?\}\{', text)
    fte_tbl = out['isANONfte']
    grand = re.findall(r'\\FteGrandTotalFormat\{\\WorkEffortValue\{([^}]*)\}', out['isANONschedule'])
    sums = re.findall(r'\\WorkEffortSumCell\{\\WorkEffortValue\{([^}]*)\}', out['isANONworkEffort'])
    n = P.n_years
    assert grand == [sums[3 * n], sums[3 * n + 1]]                                    # the team's funded and not funded months
    fte_totals = [m for m in months(fte_tbl) if m][-1]                                # the grand total of funded + unfunded
    assert Decimal(fte_totals) == Decimal(sums[3 * n + 2])
    hst = sum(Decimal(v) for v in re.findall(r'\\WorkEffortValue\{([\d.]+)\}\{[\d.]+\}', out['NOTANONhst']))
    assert hst == Decimal(sums[3 * n + 2])
