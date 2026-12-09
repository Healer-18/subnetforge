# Incentive model — Data collection & validation

Miners submit datasets; validators check each one for **validity**
(schema / format / label checks), **freshness** (recently collected,
not recycled), and **duplication** against the existing corpus.

## Attack surface

- **Recycled data**: old datasets re-submitted as new. Mitigated by the
  freshness factor and content hashing.
- **Duplicate farming**: the same records under different names. Mitigated
  by the duplicates ratio penalty.
- **Sybil**: stake gate per UID (see `validator.py`).

## Reward

`reward = clip((valid / total) * freshness * (1 - duplicates / total), 0, 1)`
where freshness is 1.0 for fresh data, 0.5 for stale data.
