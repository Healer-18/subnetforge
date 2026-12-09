# SubnetForge — Bittensor Subnet Launch Kit & AI Copilot

> **2026 Bittensor Global Hackathon — Track 2: Developer Tools & Infrastructure.**
> Turn "build a Bittensor subnet" from weeks of manual assembly into a
> **10-minute guided generation**: scaffolding + incentive templates +
> AI copilot + pre-chain self-checks, producing a repo that runs on testnet.

## Why this exists

Every new subnet team re-does the same work: copy the subnet template,
write a miner, write a validator, invent a reward function, guess at
anti-gaming, and discover the lock cost / tempo / registration steps by
trial and error. SubnetForge generates all of it — with the incentive
pitfalls already handled — and checks the result before it ever touches
a chain.

## Install

```bash
pip install subnetforge        # PyPI (once published)
# or, from source:
pip install -e .
```

Python 3.11+.

## Usage

```bash
# 1. Scaffold a subnet (6-step wizard)
forge init
# non-interactive:
forge init --name my-llm-subnet --template llm-scoring --yes

# 2. Static incentive self-check (no execution, no network)
forge check ./my-llm-subnet

# 3. Read-only chain parameter validation (never signs, never spends)
forge validate --netuid 1
forge validate --offline

# 4. AI copilot (BYOK — bring your own OpenAI-compatible key)
forge copilot "How do I set weights without getting copied?"
forge copilot "..." --api-key <key> --base-url https://llm.chutes.ai/v1
```

## Incentive templates (6)

| Template | What it scores |
|---|---|
| `llm-scoring` | LLM output quality, with duplicate/template penalties |
| `data-validation` | Dataset validity, freshness, de-duplication |
| `prediction-market` | Brier-scored forecasts vs delayed ground truth |
| `storage-compute` | Verified storage/compute proofs × uptime |
| `image-scoring` | Image quality with near-duplicate penalties |
| `signal-scoring` | Risk-adjusted (Sharpe-style) trading signals, staleness penalty |

Every generated project ships with a pure-Python `reward.py` (no bittensor
dependency, so tests run anywhere), a miner/validator skeleton, tests, a
testnet deploy script, and `INCENTIVE.md` documenting the attack surface.

## What `forge check` looks for

| Rule | Checks |
|---|---|
| R0 reward-present | A `reward()` / `score()` function exists |
| R1 reward-bounded | Rewards clipped/normalised to [0, 1] |
| R2 anti-duplication | Duplicate/template-output detection |
| R3 anti-weight-copy | Weights clipped/normalised before `set_weights()` |
| R4 anti-sybil | Stake / identity gating per UID |
| R5 emission-bounded | Total emission normalised to a fixed sum |
| R6 edge-cases | Empty-response / division-by-zero guards |

## Architecture

```
src/subnetforge/
  cli.py        Typer app: init / check / validate / copilot
  wizard.py     6-step guided scaffolding wizard
  checker.py    Static incentive self-check (rules R0–R6)
  validate.py   Read-only chain checks (SDK → public RPC → offline)
  templates.py  Template registry + Jinja2 rendering
  copilot.py    BYOK AI copilot (OpenAI-compatible, stdlib HTTP)
templates/
  _shared/      miner / validator / README / tests / deploy skeletons
  <mode>/       description.md + reward.py.jinja per incentive mode
web-studio/     (planned) visual wizard — see web-studio/README.md
copilot/        (planned) RAG knowledge base — see copilot/README.md
```

## Design principles

- **Zero wallet, zero TAO, zero cost to run.** `forge check` is static
  text analysis; `forge validate` is read-only; the copilot is BYOK.
  Nothing here creates a wallet, signs, or submits a transaction.
- **Generated code passes its own checks.** Every template's reward
  function is clipped, duplicate-aware, and edge-case guarded, so a fresh
  `forge init` followed by `forge check` is green.
- **Graceful degradation.** No SDK? No network? `forge validate` falls
  back to documented reference values and says so.

## Roadmap

- [x] CLI: init / check / validate / copilot (MVP, 2026-12-09)
- [ ] Web Studio: visual wizard (step progress, parameter forms, live validation)
- [ ] Copilot RAG: indexed docs (subnet-template, Yuma consensus, known subnets)
- [ ] `forge init` templates: +2 modes (video scoring, RAG retrieval scoring)
- [ ] PyPI release: `pip install subnetforge`

## License

MIT — see [LICENSE](LICENSE).
