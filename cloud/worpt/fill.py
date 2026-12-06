"""WorPT Fill: chooses the weeks of the boxes left as ? or ?5-10 so each person's funded FTE meets their targets.

Rules (agreed with the PI, December 2026):
  * A box's funded weeks are as typed (fixed), '?' (WorPT chooses) or '?5-10' (WorPT chooses from 5 to 10 funded weeks
    for the whole item).
  * Targets are funded FTE per year, one per person and year, optional. Collaborators are always unfunded, so theirs are ignored.
  * Unfunded weeks stay as typed, on top of the funded ones.
  * First the targets, then each range's middle, then equal shares among a person's bare '?' boxes. A box's weeks spread
    over the years by its timeline, as everywhere in WorPT, so a box that runs across years ties those years together.
  * A '?' in a "team" box is one number, which every team member not named on the item gets.
  * A bare '?' that no target reaches (its person has none, or the item has no timeline) is left unfilled and reported;
    a range with no target reaching it gets its middle.
  * A target counts as met when the person's funded FTE, rounded as in the tables, equals it. Misses are reported with a
    likely reason; the best weeks found are written all the same.
"""
import numpy as np
from scipy.optimize import lsq_linear
from .effort import WEEKS_PER_YEAR, SMALL_FTE, SMALL_STEP, DEFAULT_STEP, week_index, compute, mround

WEEKS_STEP = 0.1          # chosen weeks are rounded to a tenth of a week
PREFER = 1e-3             # how much the middles and equal shares count against the targets
NUDGE = 2.0               # after rounding, a box may move up to this many weeks to make a rounded FTE land on its target


def fill_range(spec):
    """The weeks a Fill may choose for a box: (low, high), with high None for a bare '?'; None for weeks as typed."""
    if not spec: return None
    if spec == '?': return 0.0, None
    lo, hi = spec[1:].split('-')
    return float(lo), float(hi)


def collaborator(m):
    return (not m['us']) or (m['role'] or '').strip().lower().startswith('coll')


def leaves_of(items):
    """The items effort is entered on: below a task category and without subtasks."""
    parents = {i['parent_id'] for i in items}
    return [i for i in items if i['parent_id'] is not None and i['id'] not in parents]


def year_fractions(leaves, n_years):
    """For each leaf, the share of its timeline's weeks in each year (as in the effort engine)."""
    n_w, ww = WEEKS_PER_YEAR * n_years, np.arange(WEEKS_PER_YEAR * n_years)
    has = lambda i: i['start_year'] and i['start_week'] and i['end_year'] and i['end_week']
    qs = np.array([week_index((i['start_year'], i['start_week'])) if has(i) else -1 for i in leaves], int)
    qe = np.array([week_index((i['end_year'], i['end_week'])) if has(i) else -2 for i in leaves], int)
    inside = (ww >= qs[:, None]) & (ww <= qe[:, None])
    span = inside.sum(1)
    return np.divide(inside.reshape(len(leaves), n_years, WEEKS_PER_YEAR).sum(2), span[:, None],
                     out=np.zeros((len(leaves), n_years)), where=span[:, None] > 0)


def plan(data, weeks_per_fte=52):
    """The weeks Fill would write: dict(weeks={assignment id: weeks}, unfilled=[assignment ids], ignored=[member ids],
    boxes=[...], rows=[...]) where boxes and rows describe the problem for the report."""
    n_years = data['proposal']['n_years']
    members = data['members']
    leaves = leaves_of(data['items'])
    li = {i['id']: k for k, i in enumerate(leaves)}
    frac = year_fractions(leaves, n_years) / weeks_per_fte                          # (leaves, years): FTE per week of effort
    work = [a for a in data['assignments'] if a['item_id'] in li]
    named = {}
    for a in work:
        if not a['is_team']: named.setdefault(a['item_id'], set()).add(a['member_id'])
    covers = lambda a: [a['member_id']] if not a['is_team'] else [m['id'] for m in members if m['id'] not in named.get(a['item_id'], set())]

    # The targets: (member, year) rows, for people who may have funded effort.
    mi = {m['id']: k for k, m in enumerate(members)}
    tgt = np.full((len(members), n_years), np.nan)
    ignored = []
    for m in members:
        t = (list(m.get('targets') or []) + [None] * n_years)[:n_years]
        if collaborator(m):
            if any(v is not None for v in t): ignored.append(m['id'])
            continue
        tgt[mi[m['id']]] = [np.nan if v is None else v for v in t]
    rows = np.argwhere(~np.isnan(tgt))                                              # (k, 2): member index, year

    # Fixed effort (typed funded weeks, and all unfunded weeks) per person and year, and each box's reach, in FTE per week.
    boxes = [a for a in work if a['fill']]
    typed, unfunded = np.zeros((len(members), n_years)), np.zeros((len(members), n_years))
    reach = np.zeros((len(members), n_years, len(boxes)))
    for a in work:
        f, who = frac[li[a['item_id']]], [mi[p] for p in covers(a) if p in mi]
        typed[who] += ((0 if a['fill'] else a['weeks']) + a['unfunded']) * f       # all their weeks: funded and unfunded
        unfunded[who] += a['unfunded'] * f
    fixed = typed - unfunded                                                          # funded
    for j, a in enumerate(boxes):
        reach[[mi[p] for p in covers(a) if p in mi], :, j] = frac[li[a['item_id']]]
    A = reach[rows[:, 0], rows[:, 1]]
    b = tgt[rows[:, 0], rows[:, 1]] - fixed[rows[:, 0], rows[:, 1]]

    rng = [fill_range(a['fill']) for a in boxes]
    lo = np.array([r[0] for r in rng], float)
    hi = np.array([np.inf if r[1] is None else r[1] for r in rng], float)
    bare = np.array([r[1] is None for r in rng], bool)
    reached = (A > 0).any(0) if len(rows) else np.zeros(len(boxes), bool)
    unfilled = bare & ~reached
    free = ~unfilled

    # Preferences, weak against the targets: each range's middle; equal shares among each person's reached bare boxes.
    pref = [(np.eye(len(boxes))[j] / weeks_per_fte, (lo[j] + hi[j]) / 2 / weeks_per_fte) for j in np.nonzero(~bare)[0]]
    for p in range(len(members)):
        mine = np.nonzero(bare & reached & reach[p].any(0))[0]
        pref += [((np.eye(len(boxes))[i] - np.eye(len(boxes))[k]) / weeks_per_fte, 0.0) for i, k in zip(mine[:-1], mine[1:])]
    pref += [(np.eye(len(boxes))[j] * 1e-3 / weeks_per_fte, 0.0) for j in np.nonzero(bare)[0]]   # a tie-break toward fewer weeks
    M = np.vstack([A] + [PREFER * r for r, _ in pref]) if pref else A
    v = np.concatenate([b, [PREFER * t for _, t in pref]])

    x = np.zeros(len(boxes))
    if free.any():
        sol = lsq_linear(M[:, free], v, bounds=(lo[free], hi[free]), method='bvls')
        x[free] = sol.x
    x = np.clip(np.round(x / WEEKS_STEP) * WEEKS_STEP, lo, hi)
    x[unfilled] = 0.0

    # The tables round funded FTE, so a funded FTE right on target after the weeks are rounded can still round off it:
    # move one box at a time by tenths of a week (up to NUDGE weeks) where that lands a missed target without losing another.
    step = np.array([m['fte_accuracy'] or DEFAULT_STEP for m in members], float)[:, None]
    rnd = lambda v: mround(v, np.where(v < SMALL_FTE, SMALL_STEP, step), data['proposal']['rounding'])
    funded = lambda x: rnd(fixed + reach @ x)
    met = lambda x: np.abs(funded(x) - tgt) < 1e-9                                   # False where there is no target
    tries = np.concatenate([d * np.arange(1, int(round(NUDGE / WEEKS_STEP)) + 1) * WEEKS_STEP for d in (1, -1)])
    tries = tries[np.argsort(np.abs(tries), kind='stable')]
    for p, y in np.argwhere(~np.isnan(tgt) & ~met(x)):
        if met(x)[p, y]: continue
        best = met(x).sum()
        for j in np.nonzero((reach[p, y] > 0) & free)[0]:
            cand = np.clip(x[j] + tries, lo[j], hi[j])
            for c in cand:
                x2 = x.copy(); x2[j] = round(c, 6)
                ok = met(x2)
                if ok[p, y] and ok.sum() > best: x = x2; break
            if met(x)[p, y]: break
    return dict(weeks={a['id']: float(round(w, 6)) for a, w, u in zip(boxes, x, unfilled) if not u},
                unfilled=[a['id'] for a, u in zip(boxes, unfilled) if u], ignored=ignored,
                boxes=boxes, lo=lo, hi=hi, x=x, reach=reach, targets=tgt)


def misses(plan_, prop, members):
    """The targets not met once the weeks are written, from the effort engine's own (rounded) funded FTE, each with a
    likely reason."""
    r = compute(prop.members, prop.goals, prop.n_years, prop.weeks_per_fte, prop.rounding)
    funded = r['person_year'][:, :, 2]
    row_of = {s: k for k, s in enumerate(r['ids'])}
    tgt, reach, x, lo, hi = plan_['targets'], plan_['reach'], plan_['x'], plan_['lo'], plan_['hi']
    step = {m.id: m.fte_accuracy or 0.05 for m in prop.members}
    out = []
    for p, y in np.argwhere(~np.isnan(tgt)):
        m = members[p]
        got, want = float(funded[row_of[m['short_id']], y]), float(tgt[p, y])
        if abs(got - want) < 1e-9: continue
        on = np.nonzero(reach[p, y] > 0)[0]
        s = step[m['short_id']] if want >= 0.1 else 0.01
        if abs(want / s - round(want / s)) > 1e-6:
            why = f'their FTE is rounded to steps of {s:g}, so {want:g} cannot come out exactly'
        elif not len(on):
            why = f'none of their ? boxes runs in year {y + 1}; their typed weeks give {got:g}'
        elif got < want and np.all(x[on] >= hi[on] - 1e-9):
            why = f'their ? boxes running in year {y + 1} are at the top of their ranges'
        elif got > want and np.all(x[on] <= lo[on] + 1e-9):
            why = f'their typed weeks (and the low ends of their ranges) already give {got:g}'
        else:
            why = 'it pulls against their targets in other years (a box that runs across years), or a team box shared with others'
        out.append(dict(member_id=m['id'], year=int(y) + 1, target=want, funded=got, reason=why))
    return out
