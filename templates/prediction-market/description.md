# Incentive model — Prediction market

Miners submit probabilistic forecasts; validators score them against
delayed ground truth with the **Brier score**: the closer the forecast
to the realised outcome, the higher the reward. Confident-but-wrong
forecasts are punished quadratically.

## Attack surface

- **Hedging / copying the consensus**: mitigated by scoring against the
  realised outcome only, not against other miners.
- **Stale forecasts**: forecasts submitted after the outcome is knowable
  must be rejected at the validator (timestamp check) — not scored here.
- **Sybil**: stake gate per UID (see `validator.py`).

## Reward

`reward = clip(1 - (forecast - outcome) ** 2, 0, 1)` (Brier score).
A perfect forecast scores 1; a confident wrong one scores near 0.
