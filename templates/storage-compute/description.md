# Incentive model — Storage / compute proof

Miners prove they hold data or run compute: validators issue random
challenges and check the proofs. Reward scales with the **verified
fraction** of challenges passed and the miner's **uptime**.

## Attack surface

- **Fake proofs**: challenges are random and time-boxed; unverified
  challenges score 0.
- **Selective availability**: uptime factor punishes miners that are only
  online when challenged.
- **Sybil**: stake gate per UID (see `validator.py`).

## Reward

`reward = clip((verified / total) * uptime, 0, 1)`.
