import pytest
from worpt import about


@pytest.fixture(autouse=True)
def no_github(monkeypatch):
    """Tests never ask GitHub for the latest versions (tests that need an answer give their own)."""
    def offline(*a): raise OSError('tests do not ask GitHub')
    monkeypatch.setattr(about, 'latest_commit', offline)
    monkeypatch.setattr(about, '_cache', dict(at=-about.TTL, value=None))


@pytest.fixture(autouse=True)
def no_previews(request, monkeypatch):
    """Only the preview tests compile previews: elsewhere a table request would compile one, which on a small server
    takes a second or more per table and adds nothing to what those tests check."""
    from worpt import preview
    if request.module.__name__ != 'test_preview':
        monkeypatch.setattr(preview, 'render', lambda name, latex, block=None, macros='': dict(error='Previews are not made in these tests.'))


def pytest_terminal_summary(terminalreporter):
    """At the end of every run, say plainly which tests did not run and why: a skipped test checks nothing, and the run's
    last line ("... passed, 25 skipped") is easy to read as all is well. The run still counts as a pass: the tests that ran
    passed (or failed, as shown above)."""
    import collections
    skipped = terminalreporter.stats.get('skipped', [])
    if not skipped: return
    def why(rep):
        r = rep.longrepr
        return (r[2] if isinstance(r, tuple) else str(r)).replace('Skipped: ', '', 1).strip()
    reasons = collections.Counter(why(rep) for rep in skipped)
    tr = terminalreporter
    tr.section('TESTS THAT DID NOT RUN', sep='=', yellow=True, bold=True)
    tr.line(f'{len(skipped)} test{"s" if len(skipped) > 1 else ""} did not run, so they checked nothing. Why (how many, reason):', yellow=True)
    for reason, n in reasons.most_common(): tr.line(f'  {n:4d}  {reason}')
    tr.line('The rest ran. To have these run too, fix the reason given (often something missing on this machine).')
