# Incentive model — LLM inference scoring

Miners answer prompts; validators score each response for **quality**
(0–1, e.g. from a judge model or reference comparison) and penalise
**duplication**: responses near-identical to earlier ones in the round
(similarity above 0.85) are treated as copies and scored near zero.

## Attack surface

- **Template gaming**: miners returning canned / templated answers. Mitigated
  by the similarity penalty and by rotating prompts per round.
- **Weight copying**: validators clip and normalise weights before
  `set_weights()` (see `validator.py`).
- **Sybil**: one entity running many UIDs still needs stake per UID
  (see `MIN_STAKE_TAO` in `validator.py`).

## Reward

`reward = clip(quality * (1 - duplication_penalty), 0, 1)` where the
duplication penalty is 0.9 when similarity > 0.85, else 0. Empty responses
score 0.
