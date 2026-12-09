"""Static incentive-mechanism self-check (`forge check`).

Pure static analysis of a subnet project's source text — no execution, no
network. Each rule maps to a failure mode the Bittensor judging criteria
weight heavily (incentive design is ~30% of the score): unbounded rewards,
duplication/template gaming, weight copying, Sybil (one entity, many UIDs),
unbounded emissions, and missing edge-case guards.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from rich.console import Console
from rich.table import Table

console = Console()

SEVERITY_ORDER = {"FAIL": 0, "WARN": 1, "INFO": 2, "PASS": 3}


@dataclass
class Finding:
    rule: str
    severity: str  # PASS | WARN | FAIL | INFO
    detail: str
    fix: str


@dataclass
class Report:
    project: Path
    findings: list[Finding] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(f.severity != "FAIL" for f in self.findings)


def _read_sources(project: Path) -> dict[str, str]:
    """Read the project's Python sources as plain text (never executes them)."""
    sources: dict[str, str] = {}
    for path in sorted(project.rglob("*.py")):
        if "__pycache__" in path.parts or ".venv" in path.parts:
            continue
        try:
            sources[str(path.relative_to(project))] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
    return sources


def run_checks(project: Path) -> Report:
    report = Report(project=project)
    sources = _read_sources(project)
    blob = "\n".join(sources.values())
    lower = blob.lower()

    # R0 — a reward function must exist at all.
    if "def reward" not in lower and "def score" not in lower:
        report.findings.append(
            Finding(
                rule="R0 reward-present",
                severity="FAIL",
                detail="No reward() / score() function found in any .py file.",
                fix="Add a reward.py with a reward(response, reference, ...) -> float function.",
            )
        )
        return report  # without a reward function the other rules are meaningless

    # R1 — rewards must be bounded (clipped / normalised to [0, 1]).
    bounded = any(tok in lower for tok in ("clip(", "min(1", "max(0", "min(max(", "normalize", "normalise"))
    report.findings.append(
        Finding(
            rule="R1 reward-bounded",
            severity="PASS" if bounded else "WARN",
            detail="Reward output is clipped/normalised to [0, 1]."
            if bounded
            else "No clipping/normalisation found — a single outlier can dominate emissions.",
            fix="Clamp the reward, e.g. reward = min(1.0, max(0.0, raw)).",
        )
    )

    # R2 — duplication / template gaming must be penalised.
    dedup = any(
        tok in lower
        for tok in ("duplicat", "similarity", "dedupe", "dedup", "template", "hash(", "jaccard", "cosine")
    )
    report.findings.append(
        Finding(
            rule="R2 anti-duplication",
            severity="PASS" if dedup else "WARN",
            detail="Duplicate/template-output detection present."
            if dedup
            else "No duplicate or template-output detection — miners can farm rewards with copies.",
            fix="Hash or embed responses and penalise near-duplicates (similarity > threshold).",
        )
    )

    # R3 — weights must not be copyable verbatim (clip / normalise before set_weights).
    weight_safe = any(
        tok in lower for tok in ("set_weights", "weights", "clip", "normali")
    ) and ("clip" in lower or "normali" in lower)
    report.findings.append(
        Finding(
            rule="R3 anti-weight-copy",
            severity="PASS" if weight_safe else "WARN",
            detail="Weights are clipped/normalised before being set."
            if weight_safe
            else "No weight clipping/normalisation found — copied weights can game consensus.",
            fix="Normalise weights to sum 1 and clip outliers before set_weights().",
        )
    )

    # R4 — Sybil resistance: one entity running many UIDs.
    sybil = any(
        tok in lower
        for tok in ("stake", "sybil", "identity", "coldkey", "min_stake", "registration")
    )
    report.findings.append(
        Finding(
            rule="R4 anti-sybil",
            severity="PASS" if sybil else "INFO",
            detail="Stake/identity checks present."
            if sybil
            else "No stake or identity checks — consider a minimum-stake or coldkey gate.",
            fix="Gate rewards by stake or require a registered coldkey per miner.",
        )
    )

    # R5 — emissions must be bounded (weights sum to 1 / total reward capped).
    bounded_emission = any(
        tok in lower for tok in ("sum(weights", "sum(rewards", "/ total", "softmax", "sum == 1", "sum(weights) == 1")
    )
    report.findings.append(
        Finding(
            rule="R5 emission-bounded",
            severity="PASS" if bounded_emission else "WARN",
            detail="Total emission is bounded (weights/rewards normalised to a fixed sum)."
            if bounded_emission
            else "No normalisation of total emission found — rewards can inflate unboundedly.",
            fix="Normalise weights so they sum to 1 before setting them on-chain.",
        )
    )

    # R6 — edge-case guards (empty responses, division by zero).
    guards = any(
        tok in lower
        for tok in ("if not response", "if response is none", "try:", "except", "len( == 0", "== 0:", "or 1e-9", "+ 1e-9")
    )
    report.findings.append(
        Finding(
            rule="R6 edge-cases",
            severity="PASS" if guards else "INFO",
            detail="Edge-case guards (empty input / division-by-zero) present."
            if guards
            else "No obvious edge-case guards — empty responses may crash scoring.",
            fix="Guard empty responses and add an epsilon to denominators.",
        )
    )
    return report


def print_report(report: Report) -> None:
    table = Table(title=f"Incentive self-check — {report.project}")
    table.add_column("Rule", style="cyan")
    table.add_column("Result", justify="center")
    table.add_column("Detail")
    table.add_column("Fix / suggestion")
    for f in sorted(report.findings, key=lambda x: SEVERITY_ORDER[x.severity]):
        style = {"PASS": "green", "WARN": "yellow", "FAIL": "red", "INFO": "blue"}[f.severity]
        table.add_row(f.rule, f"[{style}]{f.severity}[/{style}]", f.detail, f.fix)
    console.print(table)
    if report.passed:
        console.print("[bold green]No FAIL findings.[/bold green] Review WARN/INFO items before testnet.")
    else:
        console.print("[bold red]FAIL findings present — fix them before deploying.[/bold red]")
