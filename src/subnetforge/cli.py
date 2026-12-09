"""SubnetForge CLI — `forge init|check|validate|copilot`.

Track 2, 2026 Bittensor Global Hackathon. Everything here is read-only
towards the chain unless the user explicitly asks for a deployment script;
`forge` never creates a wallet, never signs, never submits a transaction.
"""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from subnetforge import __version__
from subnetforge import checker, templates, wizard
from subnetforge import copilot as copilot_lib
from subnetforge import validate as validate_lib

app = typer.Typer(
    name="forge",
    help="SubnetForge — scaffold a Bittensor subnet in minutes, not weeks.",
    no_args_is_help=True,
)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        console.print(f"subnetforge {__version__}")
        raise typer.Exit()


@app.callback()
def _main(
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        help="Show the SubnetForge version and exit.",
        callback=_version_callback,
        is_eager=True,
    ),
) -> None:
    """SubnetForge — Bittensor subnet launch kit & AI copilot."""


@app.command()
def init(
    name: str = typer.Option(None, "--name", "-n", help="Project name (default: prompt)."),
    template: str = typer.Option(
        None, "--template", "-t", help=f"Incentive template ({', '.join(templates.TEMPLATE_IDS)})."
    ),
    path: Path = typer.Option(
        None, "--path", "-p", help="Output directory (default: ./{name})."
    ),
    netuid: int = typer.Option(None, "--netuid", help="Target subnet UID (optional)."),
    description: str = typer.Option(None, "--description", "-d", help="One-line project description."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Non-interactive: accept defaults."),
) -> None:
    """Scaffold a new subnet project with a 6-step guided wizard."""
    try:
        out = wizard.run_wizard(
            name=name,
            template=template,
            path=path,
            netuid=netuid,
            description=description,
            non_interactive=yes,
        )
    except wizard.WizardError as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise typer.Exit(code=1)
    console.print(f"\n[bold green]Done.[/bold green] Project created at [cyan]{out}[/cyan]")
    console.print("Next steps:")
    console.print(f"  cd {out}")
    console.print("  forge check .            # static incentive self-check")
    console.print("  forge validate --offline # read-only chain parameter check")
    console.print("  pytest                   # run the generated reward tests")


@app.command()
def check(
    project: Path = typer.Argument(
        Path("."), help="Subnet project directory to check (default: current directory)."
    ),
) -> None:
    """Run the static incentive-mechanism self-check on a subnet project."""
    report = checker.run_checks(project)
    checker.print_report(report)
    raise typer.Exit(code=0 if report.passed else 1)


@app.command()
def validate(
    netuid: int = typer.Option(1, "--netuid", help="Subnet UID to validate against."),
    network: str = typer.Option("finney", "--network", help="Network: finney or test."),
    offline: bool = typer.Option(
        False, "--offline", help="Skip network calls; use static reference values only."
    ),
) -> None:
    """Read-only on-chain parameter validation (never signs, never spends)."""
    result = validate_lib.run_validation(netuid=netuid, network=network, offline=offline)
    validate_lib.print_result(result)
    raise typer.Exit(code=0)


@app.command()
def copilot(
    question: str = typer.Argument(None, help="Question to ask the AI copilot."),
    api_key: str = typer.Option(None, "--api-key", help="OpenAI-compatible API key (BYOK)."),
    base_url: str = typer.Option(
        "https://api.openai.com/v1", "--base-url", help="OpenAI-compatible base URL."
    ),
    model: str = typer.Option("gpt-4o-mini", "--model", help="Model name for the BYOK backend."),
) -> None:
    """Ask the AI copilot (BYOK — bring your own OpenAI-compatible key)."""
    copilot_lib.ask(question=question, api_key=api_key, base_url=base_url, model=model)


if __name__ == "__main__":
    app()
