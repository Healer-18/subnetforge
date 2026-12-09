"""AI Copilot (`forge copilot`) — BYOK by design.

The copilot never pays for inference: it only calls an OpenAI-compatible
endpoint with a key the user supplies (Chutes SN64, OpenAI, Nineteen.ai,
or any other compatible backend). Without a key it prints setup
instructions and exits 0. Uses only the standard library for HTTP.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from rich.console import Console

console = Console()

SYSTEM_PROMPT = (
    "You are SubnetForge Copilot, an expert on Bittensor subnets. "
    "Answer concisely and practically: Bittensor SDK (btcli / bittensor), "
    "the subnet template (miner.py / validator.py / reward.py), Yuma "
    "consensus, incentive design (anti-gaming, anti-Sybil, weight copying), "
    "and testnet deployment. When unsure, say so and point at the official docs."
)


def ask(*, question: str | None, api_key: str | None, base_url: str, model: str) -> None:
    key = api_key or os.environ.get("SUBNETFORGE_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not question:
        console.print(
            "[bold]SubnetForge Copilot[/bold] — Bittensor subnet expert (BYOK).\n"
            "Usage: forge copilot \"How do I set weights?\" --api-key <key>\n"
            "The key is yours: pass --api-key, or set SUBNETFORGE_API_KEY / OPENAI_API_KEY.\n"
            "Compatible backends: Chutes (SN64), OpenAI, Nineteen.ai (SN19), any OpenAI-compatible endpoint.\n"
            "This tool never pays for inference itself."
        )
        return
    if not key:
        console.print(
            "[yellow]No API key found.[/yellow] Copilot is BYOK — bring your own key:\n"
            "  forge copilot \"...\" --api-key <key> --base-url https://llm.chutes.ai/v1 --model <model>\n"
            "or set SUBNETFORGE_API_KEY. No key is stored by this tool."
        )
        return
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question},
            ],
            "temperature": 0.2,
        }
    ).encode()
    url = base_url.rstrip("/") + "/chat/completions"
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        console.print(f"[bold red]Backend error {exc.code}:[/bold red] {exc.read().decode(errors='replace')[:500]}")
        return
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        console.print(f"[bold red]Could not reach {url}:[/bold red] {exc}")
        return
    try:
        answer = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        console.print(f"[bold red]Unexpected response:[/bold red] {str(data)[:500]}")
        return
    console.print(f"[bold]Copilot:[/bold]\n{answer}")
