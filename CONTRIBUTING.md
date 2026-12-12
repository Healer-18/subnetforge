# Contributing to SubnetForge

Thanks for your interest. SubnetForge is a Bittensor subnet launch kit built for the 2026 Bittensor Global Hackathon (Track 2: Developer Tools).

## Development setup

```bash
git clone https://github.com/Healer-18/subnetforge.git
cd subnetforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m pytest -q   # 13 tests, all should pass
```

Requires Python 3.11+.

## Ground rules

- **Zero wallet, zero TAO, zero cost.** Nothing in this repo may require a wallet, on-chain transactions, or paid services to run or test.
- **Tests before features.** New behavior needs a test; the full suite must stay green (`python -m pytest -q`).
- **Every claim checkable.** Numbers and rules in docs must match the code (e.g. `forge check` rules R0-R6 live in `src/subnetforge/checker.py`).
- **Graceful degradation.** Missing optional inputs should produce a clear message, not a stack trace.

## Pull requests

1. Fork and branch from `main`.
2. Keep changes small and focused; one concern per PR.
3. Describe what changed and how you verified it (test output counts).
4. CI must pass on Python 3.11 and 3.12.

## Reporting issues

Open an issue with: what you ran, what you expected, what happened, and your Python version. Template or checker bugs: include the template name / rule id (R0-R6) if relevant.
