"""WorPT effort engine: turns weeks assigned on work-plan items into FTE.

Rules (see the WorPT design decisions):
  * Effort, people and timelines live only on lowest-level items (goal > task > subtask).
  * Timelines are in weeks: 52 to a year, 13 to a quarter. An item's weeks of effort are split across years in
    proportion to its timeline's weeks that fall in each year.
  * Person FTE per year = weeks that year / weeks_per_fte, rounded to a step: 0.01 below 0.1 FTE,
    otherwise the person's FTE accuracy (default 0.05); rounding='nearest' (default) or 'up'.
  * An assignment's weeks are its funded weeks; its unfunded weeks come on top (total = weeks + unfunded).
  * Funded and unfunded FTE are each rounded on their own; total = funded + unfunded. All-years figures are sums of
    rounded yearly values.
  * "team" gives its weeks to every team member not named on that item.
  * Collaborators (role "coll..." or a non-US institution) are always 100% unfunded.
  * Parents roll up from their children: FTE is summed, the timeline spans the children.
Nothing is dropped silently: anything incomplete is reported in `checks`, and so is anyone over full time (warnings only).
"""
from dataclasses import dataclass, field
import json
import numpy as np

TEAM = 'team'
SMALL_FTE, SMALL_STEP, DEFAULT_STEP = 0.1, 0.01, 0.05
WEEKS_PER_YEAR, WEEKS_PER_QUARTER = 52, 13       # a timeline's calendar (not the same as weeks_per_fte, the weeks in one FTE)


def week_index(yw):
    """(year, week), both counted from 1, as a week counted from 0 over the whole project."""
    return (yw[0] - 1) * WEEKS_PER_YEAR + yw[1] - 1


def year_week(w):
    return None if w is None else (int(w) // WEEKS_PER_YEAR + 1, int(w) % WEEKS_PER_YEAR + 1)


@dataclass
class Member:
    id: str
    role: str = ''
    us: bool = True
    fte_accuracy: float | None = None
    targets: list = None    # per year: the funded FTE Fill aims for, or None (no target that year)

    @property
    def collaborator(self):
        return (not self.us) or self.role.strip().lower().startswith('coll')


@dataclass
class Assignment:
    person: str          # a member id, or "team"
    weeks: float = 0.0   # funded weeks (a collaborator's are unfunded all the same)
    unfunded: float = 0.0   # unfunded weeks, on top of the funded ones
    lead: bool = False
    filled: bool = False    # weeks chosen by Fill (a ? box), not typed


@dataclass
class Item:
    title: str
    children: list = field(default_factory=list)
    short_title: str = ''        # what the schedule and task management tables show, when given (else the title)
    description: str = ''        # a note on the item (for a paper, "Paper N: title", its description in the papers list)
    start: tuple | None = None   # (year, week), both counted from 1; week 1 to 52
    end: tuple | None = None
    assignments: list = field(default_factory=list)
    parts: list | None = None    # several stretches of time, [((year, week), (year, week)), ...] (start and end are the
                                 # first's start and the last's end); None: one stretch, start to end


def weeks_mask(items, n_years):
    """(items x weeks) True where an item's timeline (each of its parts) covers a week; and each item's first and last
    week (-1 and -2 when it has no timeline)."""
    n_w = WEEKS_PER_YEAR * n_years
    qs = np.array([week_index(it.start) if it.start else -1 for it in items], int)
    qe = np.array([week_index(it.end) if it.end else -2 for it in items], int)
    ww = np.arange(n_w)
    inside = (ww >= qs[:, None]) & (ww <= qe[:, None])
    for k, it in enumerate(items):
        if it.parts and it.start and it.end:
            inside[k] = np.any([(ww >= week_index(a)) & (ww <= week_index(b)) for a, b in it.parts], axis=0)
    return inside, qs, qe


def segments_of(text):
    """An item's parts as stored (JSON, [[[year, week], [year, week]], ...]; '' for one stretch): [((y, w), (y, w)), ...],
    or None for one stretch (or nothing readable)."""
    if not text: return None
    try:
        v = json.loads(text) if isinstance(text, str) else text
        out = [(tuple(int(x) for x in a), tuple(int(x) for x in b)) for a, b in v]
    except (ValueError, TypeError):
        return None
    return out if len(out) > 1 else None


def parts_note(it):
    """What the task lists say after an item's title when its timeline is in several parts: "yearly" (one part a year,
    the same weeks, in years one after another) or "3 parts"; '' for one stretch."""
    if not it.parts or len(it.parts) < 2: return ''
    ys = [a[0] for a, b in it.parts]
    yearly = all(a[0] == b[0] for a, b in it.parts) and len({(a[1], b[1]) for a, b in it.parts}) == 1 and ys == list(range(ys[0], ys[0] + len(ys)))
    return 'yearly' if yearly else f'{len(it.parts)} parts'


@dataclass
class Check:
    level: str           # "fix" (needs attention) or "warn"
    item: str            # label such as "A1.2", or a member id
    message: str
    person: str = None   # the member id the check is about, when it is about one person
    weeks: list = None   # the stretches of weeks it is about, [first, last] counted from 0 over the project
    kind: str = None     # set on the amber warnings that may be dismissed (e.g. "fraction"); the rest stay until fixed
    about: str = None    # what a dismissable warning is about (e.g. "weeks=0.75"): if it changes, the warning comes back


SMALL_TARGET = 0.1    # funded FTE: a target this small or smaller makes a fraction of a week expected (agreed Dec 8)


def fraction_expected(m, years):
    """Whether a fraction of a week is to be expected from member m on an item in those years (0-based), so it is no
    sign of an FTE typed in a weeks box: m is a collaborator by role ("coll ..."; an international co-I is not), or m has
    a funded FTE target of SMALL_TARGET or less in every one of those years. A year with no target counts against it."""
    if m is None: return False                                            # "team", or someone not on the team
    if m.role.strip().lower().startswith('coll'): return True
    t = m.targets or []
    return len(years) > 0 and all(y < len(t) and t[y] is not None and t[y] <= SMALL_TARGET for y in years)


def from_total(weeks, unfunded, collaborator):
    """An assignment kept the old way, weeks being all the weeks with the unfunded ones among them (before December 2026,
    and in the Google Sheet version), as (funded weeks, unfunded weeks). A collaborator's weeks are all unfunded whichever
    box they are in, so they stay in the weeks box. Totals are kept; unfunded weeks above the weeks are cut to the weeks."""
    if collaborator: return float(weeks), 0.0
    u = min(float(unfunded), float(weeks))
    return float(weeks) - u, u


def mround(x, step, mode='nearest'):
    """Round to a multiple of `step`: 'nearest' (halves go up) or 'up' (ceiling)."""
    q = np.asarray(x) / step
    return np.round((np.ceil(q - 1e-9) if mode == 'up' else np.floor(q + 0.5 + 1e-9)) * step, 10)


def letters(n):
    """0 -> A, 25 -> Z, 26 -> AA ... (no limit on the number of goals)."""
    s = ''
    n += 1
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s


def label_tree(goals):
    """Return [(label, depth, item, parent_label)] in display order: A, A1, A1.1 ..."""
    out = []
    def walk(item, label, depth, parent):
        out.append((label, depth, item, parent))
        for k, child in enumerate(item.children, 1):
            walk(child, f'{label}{k}' if depth == 0 else f'{label}.{k}', depth + 1, label)
    for g, goal in enumerate(goals): walk(goal, letters(g), 0, None)
    return out


def compute(members, goals, n_years, weeks_per_fte=52, rounding='nearest'):
    """Compute person FTE per year, item FTE and roll-ups. Returns a dict of numpy arrays and checks."""
    checks, ids = [], [m.id for m in members]
    pidx = {pid: i for i, pid in enumerate(ids)}
    collab = np.array([m.collaborator for m in members], bool)
    step = np.array([m.fte_accuracy or DEFAULT_STEP for m in members], float)
    tree = label_tree(goals)
    leaves = [(lab, it) for lab, d, it, _ in tree if d > 0 and not it.children]
    for lab, d, it, _ in tree:
        if not (it.title or '').strip(): checks.append(Check('warn', lab, 'has no title', kind='untitled'))
        if it.children and it.assignments:
            checks.append(Check('fix', lab, 'has subtasks and its own effort; move its effort into a subtask (not counted until then)'))
        if d == 0 and not it.children:
            checks.append(Check('fix', lab, 'task category has no tasks'))

    # Year fractions per leaf, from the weeks of its timeline (each of its parts) that fall in each year.
    n_w = WEEKS_PER_YEAR * n_years
    inside, qs, qe = weeks_mask([it for _, it in leaves], n_years)
    span = inside.sum(1)
    frac = np.divide(inside.reshape(len(leaves), n_years, WEEKS_PER_YEAR).sum(2), span[:, None], out=np.zeros((len(leaves), n_years)), where=span[:, None] > 0)
    for (lab, it), s, e in zip(leaves, qs, qe):
        if it.start is None or it.end is None: checks.append(Check('fix', lab, 'has no timeline, so its weeks are not counted in any year'))
        elif e < s: checks.append(Check('fix', lab, 'ends before it starts'))
        elif e >= n_w: checks.append(Check('fix', lab, f'runs past year {n_years}; weeks after that are not counted'))

    # Weeks per person per leaf (total and unfunded), with "team" expanded to unnamed members.
    rows, cols, wk, uf = [], [], [], []
    by_id = {m.id: m for m in members}
    for li, (lab, it) in enumerate(leaves):
        named = {a.person for a in it.assignments if a.person.lower() != TEAM}
        if not any(a.lead for a in it.assignments): checks.append(Check('fix', lab, 'has no task lead'))
        if not it.assignments or not any(a.weeks or a.unfunded for a in it.assignments): checks.append(Check('fix', lab, 'has no weeks assigned'))
        years = np.nonzero(frac[li] > 0)[0]                      # the years the item's timeline falls in
        for a in it.assignments:
            # under a week typed in a box: perhaps an FTE typed by mistake (a warning; small numbers of weeks are allowed).
            # Not for a collaborator ("coll" role), whose effort is small by nature, nor for someone whose funded FTE target
            # is SMALL_TARGET or less in every year the item falls in; weeks Fill chose are never flagged.
            expected = fraction_expected(by_id.get(a.person), years)
            for x, what in ((a.weeks, 'weeks'), (a.unfunded, 'unfunded weeks')):
                if 0 < x < 1 and not expected and not (a.filled and what == 'weeks'):
                    checks.append(Check('warn', lab, f'{a.person} has {x:g} {what}. Verify the units (e.g., weeks and not FTE).', a.person,
                                        kind='fraction', about=f'{what}={x:g}'))
            if a.person.lower() == TEAM:
                who = [pidx[p] for p in ids if p not in named]
            elif a.person in pidx:
                who = [pidx[a.person]]
            else:
                checks.append(Check('fix', lab, f'"{a.person}" is not on the team; their weeks are not counted')); continue
            rows += who; cols += [li] * len(who); wk += [a.weeks + a.unfunded] * len(who); uf += [a.unfunded] * len(who)
    W, U = np.zeros((len(members), len(leaves))), np.zeros((len(members), len(leaves)))
    rows, cols, wk, uf = np.array(rows, int), np.array(cols, int), np.array(wk, float), np.array(uf, float)
    np.add.at(W, (rows, cols), wk)
    np.add.at(U, (rows, cols), uf)
    U[collab] = W[collab]                      # collaborators: always 100% unfunded

    # More weeks of effort on an item than its timeline has weeks: more than full time on it.
    length = np.where((qs >= 0) & (qe >= qs), inside.sum(1), 0)                     # the weeks its parts cover
    for li, pi in zip(*np.nonzero((W.T > length[:, None]) & (length[:, None] > 0))):
        checks.append(Check('fix', leaves[li][0], f'{ids[pi]} has {W[pi, li]:g} weeks of effort on a {length[li]}-week timeline, more than full time', ids[pi]))

    # Person FTE per year: funded and unfunded each rounded on its own; total = funded + unfunded.
    raw_u = U @ frac / weeks_per_fte
    raw_f = (W - U) @ frac / weeks_per_fte
    rnd = lambda x: mround(x, np.where(x < SMALL_FTE, SMALL_STEP, step[:, None]), rounding)
    fte_f, fte_u = rnd(raw_f), rnd(raw_u)
    fte_t = np.round(fte_f + fte_u, 10)
    person_year = np.stack([fte_t, fte_u, fte_f], axis=2)                                # (P, Y, [total, unfunded, funded])
    person_total = np.round(person_year.sum(1), 10)                                       # (P, 3)
    for m, t in zip(members, person_total[:, 0]):
        if t == 0: checks.append(Check('fix', m.id, 'is on no item, so no effort is counted for them'))

    # Over full time in a year, in FTE (not week by week: effort is not spread evenly over a timeline in practice).
    for pi, ys in ((pi, np.nonzero(fte_t[pi] > 1 + 1e-9)[0]) for pi in range(len(members))):
        if len(ys): checks.append(Check('warn', ids[pi], 'has more than 1.0 FTE in ' + ', '.join(f'year {y + 1} ({fte_t[pi, y]:.2f})' for y in ys),
                                        ids[pi], [[int(y) * WEEKS_PER_YEAR, int(y) * WEEKS_PER_YEAR + WEEKS_PER_YEAR - 1] for y in ys]))

    # Item FTE (unrounded) and roll-ups up the tree.
    leaf_fte = np.stack([W.sum(0), U.sum(0), W.sum(0) - U.sum(0)], 1) / weeks_per_fte
    items, by_label = {}, {}
    for (lab, it), f, s, e in zip(leaves, leaf_fte, qs, qe):
        by_label[lab] = dict(fte=f, start=s if it.start else None, end=e if it.end else None)
    for lab, d, it, parent in reversed(tree):              # children come after parents, so reverse rolls up
        node = by_label.setdefault(lab, dict(fte=np.zeros(3), start=None, end=None))
        if parent is not None:
            p = by_label.setdefault(parent, dict(fte=np.zeros(3), start=None, end=None))
            p['fte'] = p['fte'] + node['fte']
            if node['start'] is not None: p['start'] = node['start'] if p['start'] is None else min(p['start'], node['start'])
            if node['end'] is not None: p['end'] = node['end'] if p['end'] is None else max(p['end'], node['end'])
    for lab, d, it, parent in tree:
        n = by_label[lab]
        items[lab] = dict(title=it.title, depth=d, parent=parent, fte=n['fte'], start=year_week(n['start']), end=year_week(n['end']),
                          parts=[list(p) for p in it.parts] if it.parts and not it.children else None)
    return dict(ids=ids, person_year=person_year, person_total=person_total,
                project_total=np.round(person_total.sum(0), 10), items=items,
                leaf_labels=[lab for lab, _ in leaves], year_fraction=frac, weeks=W, unfunded_weeks=U, checks=checks)
