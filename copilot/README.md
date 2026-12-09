# Copilot knowledge base (planned)

The `forge copilot` command already works in BYOK mode (bring your own
OpenAI-compatible key — Chutes SN64, OpenAI, Nineteen.ai, or any compatible
endpoint). This directory will hold the RAG corpus that turns it from a
generic chat into a Bittensor specialist.

## Planned corpus

- Official docs: bittensor.com/docs (subtensor client, metagraph queries,
  EVM precompiles, Yuma consensus).
- `bittensor-subnet-template` source (miner.py / validator.py / reward.py).
- Known subnet repos and their incentive designs (with attribution).
- Taostats API reference and Metagraphed catalog entries.
- This repo's own `templates/*/description.md` attack-surface notes.

## Planned implementation

- Indexing: chunked Markdown + sqlite-vec (or Chroma) embeddings, built
  offline and shipped as a versioned artifact — no runtime scraping.
- Retrieval: top-k chunks cited in the answer, so the copilot can point at
  the exact doc page instead of hallucinating an API.
- BYOK stays: the tool never pays for inference; the user supplies the key.

## Status

Placeholder for the hackathon MVP (2026-12-09). The BYOK `forge copilot`
command is the deliverable for this milestone; RAG is the second post-MVP
milestone (see the roadmap in the repo README).
