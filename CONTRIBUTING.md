# Contributing to kerfkit

Thanks for helping. The most useful contributions are:

1. **A file that kerfkit gets wrong** (a false fail, a missed problem, a bad fix). Open an issue with the file
   attached (remove anything private), the command you ran and what you expected.
2. **A fix with a test.** Every check and fix has a small test that builds its own SVG in a few lines; add one that
   fails before your change.

## Setup

```bash
git clone https://github.com/junixlabs/kerfkit && cd kerfkit
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```

Tests run in a couple of seconds, on CPU, with no browser and no network. Please keep it that way.

## Ground rules

- Millimetres everywhere, origin top-left, y down.
- `fix` only changes what has one right answer (units, zero-length segments, exact double lines, unambiguous gaps).
  Anything that is a design decision belongs in `check` as a finding with a location.
- Messages say what the problem does to the cut and where it is, in plain words.
- New thresholds are parameters with a sensible default, not constants buried in code.
- Run `python docs/make_assets.py` if you change the example files or CLI output shown in the README.

## Pull requests

Small, focused PRs are easiest to review. CI (tests on Python 3.10 and 3.13, CodeQL) must pass. By contributing you
agree that your contribution is licensed under the MIT licence of this project.
