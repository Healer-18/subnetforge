"""Read-only on-chain parameter validation (`forge validate`).

Never creates a wallet, never signs, never submits a transaction. Tries, in
order: (1) the `bittensor` Python SDK if installed, (2) the public read-only
Metagraphed RPC proxy, (3) graceful degradation to static reference values
with a clear offline notice. Any network failure is a degraded result, never
a crash.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from rich.console import Console

console = Console()

# Static reference values from the official docs (used only when offline).
REFERENCE = {
    "finney": {
        "tempo_blocks": 100,
        "subnet_lock_cost_tao": "~100 (testnet tTAO; mainnet lock cost floats)",
        "registration_note": "Registering a subnet locks TAO; check the live lock cost before deploying.",
    },
    "test": {
        "tempo_blocks": 100,
        "subnet_lock_cost_tao": "~100 tTAO (testnet)",
        "registration_note": "Testnet TAO comes from the Discord #testnet-faucet or taoswap faucet (max 5 tTAO per claim).",
    },
}

METAGRAPH_RPC = {
    "finney": "https://api.metagraph.sh/rpc/v1/finney",
    "test": "https://api.metagraph.sh/rpc/v1/test",
}


@dataclass
class ValidationResult:
    netuid: int
    network: str
    mode: str  # sdk | rpc | offline
    checks: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _try_sdk(netuid: int) -> ValidationResult | None:
    try:
        import bittensor as bt  # type: ignore
    except Exception:
        return None
    try:
        sub = bt.Subtensor()
        mg = sub.metagraph(netuid)
        return ValidationResult(
            netuid=netuid,
            network="finney",
            mode="sdk",
            checks=[
                f"metagraph(netuid={netuid}) readable via bittensor SDK",
                f"uids: {len(mg.uids)}, stake total: {float(mg.total_stake.tao):.2f} TAO",
                f"tempo: {mg.tempo} blocks, emission: {float(mg.emission.tao):.4f} TAO/block",
            ],
        )
    except Exception as exc:  # chain unreachable, netuid missing, etc.
        return ValidationResult(
            netuid=netuid,
            network="finney",
            mode="sdk",
            checks=["bittensor SDK importable, but live read failed"],
            warnings=[f"SDK read error (degraded): {exc}"],
        )


def _try_rpc(netuid: int, network: str) -> ValidationResult | None:
    url = METAGRAPH_RPC.get(network)
    if not url:
        return None
    payload = json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": "eth_blockNumber", "params": []}
    ).encode()
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        return ValidationResult(
            netuid=netuid,
            network=network,
            mode="rpc",
            checks=["public read-only RPC unreachable"],
            warnings=[f"RPC probe failed (degraded): {exc}"],
        )
    if "result" in data:
        return ValidationResult(
            netuid=netuid,
            network=network,
            mode="rpc",
            checks=[
                f"public read-only RPC reachable ({url})",
                f"latest block: {data['result']}",
                "note: full metagraph reads need the bittensor SDK; "
                "install it with: pip install bittensor",
            ],
        )
    return None


def run_validation(*, netuid: int, network: str, offline: bool) -> ValidationResult:
    ref = REFERENCE.get(network, REFERENCE["finney"])
    if offline:
        return ValidationResult(
            netuid=netuid,
            network=network,
            mode="offline",
            checks=[
                f"offline mode — no network calls made",
                f"reference tempo: {ref['tempo_blocks']} blocks",
                f"reference subnet lock cost: {ref['subnet_lock_cost_tao']}",
            ],
            warnings=[ref["registration_note"]],
        )
    result = _try_sdk(netuid)
    if result is not None:
        return result
    result = _try_rpc(netuid, network)
    if result is not None:
        return result
    return ValidationResult(
        netuid=netuid,
        network=network,
        mode="offline",
        checks=[
            "no SDK and no reachable public RPC — degraded to static reference values",
            f"reference tempo: {ref['tempo_blocks']} blocks",
            f"reference subnet lock cost: {ref['subnet_lock_cost_tao']}",
        ],
        warnings=[ref["registration_note"], "run with network access (or pip install bittensor) for live values"],
    )


def print_result(result: ValidationResult) -> None:
    console.print(f"[bold]Chain validation[/bold] — netuid {result.netuid} on {result.network} (mode: {result.mode})")
    for c in result.checks:
        console.print(f"  [green]✓[/green] {c}")
    for w in result.warnings:
        console.print(f"  [yellow]![/yellow] {w}")
