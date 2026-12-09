# Web Studio (planned)

A visual companion to the `forge init` wizard — the dashboard-strength
part of SubnetForge.

## Planned features

- Step progress through the same 6 wizard steps as the CLI, with parameter
  forms (template picker, netuid, description, author).
- Live validation results: `forge check` findings rendered as a table,
  `forge validate` chain parameters shown next to the form.
- Generated-repo preview: file tree + syntax-highlighted `reward.py` /
  `miner.py` / `validator.py` before download.
- One-click download of the generated project as a zip.

## Planned stack

Vite + React + Tailwind, static site (deployable to Vercel / GitHub Pages).
It talks to the CLI-generated JSON (`forge init --json`, planned) or to a
local FastAPI wrapper — no backend required for the MVP: the studio can
run entirely client-side against files the CLI already generated.

## Status

Placeholder for the hackathon MVP (2026-12-09). The CLI is the deliverable
for this milestone; the studio is the first post-MVP milestone (see the
roadmap in the repo README).
