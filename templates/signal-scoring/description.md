# Incentive model — Trading signal scoring

Miners submit trading signals; validators score them on **risk-adjusted
return** (Sharpe-style: mean return over volatility) and penalise
**stale** signals that arrive after the move already happened.

## Attack surface

- **Look-ahead / stale signals**: signals timestamped after the price move
  are halved; validators must check timestamps, not just returns.
- **Volatility farming**: raw returns are divided by volatility, so
  high-variance gambles do not outscore steady signals.
- **Sybil**: stake gate per UID (see `validator.py`).

## Reward

`raw = mean(returns) / (std(returns) + 1e-9)`,
`reward = clip(0.5 + 0.5 * tanh(raw / 2), 0, 1)`, halved if stale.
