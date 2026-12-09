"""Guided 6-step `forge init` wizard + project rendering."""

from __future__ import annotations

import os
import re
import shutil
from pathlib import Path

from rich.console import Console
from rich.prompt import Confirm, Prompt

from subnetforge import templates

console = Console()


class WizardError(Exception):
    """Raised when the wizard cannot proceed (bad input, existing dir, ...)."""


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    if not slug:
        raise WizardError("Project name must contain at least one letter or digit.")
    return slug


def run_wizard(
    *,
    name: str | None,
    template: str | None,
    path: Path | None,
    netuid: int | None,
    description: str | None,
    non_interactive: bool,
) -> Path:
    """Run the 6-step wizard and render the project. Returns the output dir."""
    # Step 1 — project name
    if name is None:
        if non_interactive:
            raise WizardError("--name is required in non-interactive mode.")
        name = Prompt.ask("Step 1/6 — Project name", default="my-subnet")
    slug = _slugify(name)

    # Step 2 — incentive template
    if template is None:
        if non_interactive:
            template = "llm-scoring"
        else:
            console.print("Step 2/6 — Incentive template:")
            for tid in templates.TEMPLATE_IDS:
                info = templates.TEMPLATES[tid]
                console.print(f"  [cyan]{tid}[/cyan]  — {info['name']}: {info['summary']}")
            template = Prompt.ask(
                "Choose a template",
                choices=templates.TEMPLATE_IDS,
                default="llm-scoring",
            )
    if template not in templates.TEMPLATES:
        raise WizardError(
            f"Unknown template '{template}'. Available: {', '.join(templates.TEMPLATE_IDS)}"
        )

    # Step 3 — target netuid (optional)
    if netuid is None and not non_interactive:
        raw = Prompt.ask("Step 3/6 — Target netuid (blank = new subnet)", default="")
        netuid = int(raw) if raw.strip() else None

    # Step 4 — one-line description
    if description is None:
        if non_interactive:
            description = f"{templates.TEMPLATES[template]['name']} subnet built with SubnetForge."
        else:
            description = Prompt.ask(
                "Step 4/6 — One-line description",
                default=f"{templates.TEMPLATES[template]['name']} subnet built with SubnetForge.",
            )

    # Step 5 — author
    author = os.environ.get("SUBNETFORGE_AUTHOR", "")
    if not author and not non_interactive:
        author = Prompt.ask("Step 5/6 — Author / team name", default="Baize")
    author = author or "Baize"

    # Step 6 — confirm and generate
    outdir = path or Path.cwd() / slug
    if outdir.exists() and any(outdir.iterdir()):
        if non_interactive:
            raise WizardError(f"Output directory {outdir} already exists and is not empty.")
        if not Confirm.ask(f"Output directory {outdir} exists and is not empty. Overwrite?"):
            raise WizardError("Aborted by user.")
        shutil.rmtree(outdir)
    if not non_interactive:
        console.print(
            f"\nStep 6/6 — Ready to generate [bold]{slug}[/bold] "
            f"from template [cyan]{template}[/cyan] into [cyan]{outdir}[/cyan]."
        )
        if not Confirm.ask("Generate?", default=True):
            raise WizardError("Aborted by user.")

    context = {
        "project_name": slug,
        "project_title": name.strip(),
        "template_id": template,
        "template_name": templates.TEMPLATES[template]["name"],
        "template_summary": templates.TEMPLATES[template]["summary"],
        "sample_response": templates.TEMPLATES[template]["sample_response"],
        "sample_reference": templates.TEMPLATES[template]["sample_reference"],
        "netuid": netuid,
        "description": description,
        "author": author,
    }
    templates.render_project(template, context, outdir)
    return outdir
