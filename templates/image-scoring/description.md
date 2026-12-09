# Incentive model — Image generation scoring

Miners generate images; validators score each one for **quality**
(aesthetic / prompt-alignment score 0–1) and penalise **near-duplicates**
of images already seen this round (similarity above 0.85).

## Attack surface

- **Copy farming**: returning stock images or copies of other miners'
  outputs. Mitigated by the similarity penalty and perceptual hashing.
- **Prompt ignoring**: quality is judged against the prompt, not in isolation.
- **Sybil**: stake gate per UID (see `validator.py`).

## Reward

`reward = clip(quality * (1 - duplication_penalty), 0, 1)` where the
duplication penalty is 0.9 when similarity > 0.85, else 0.
