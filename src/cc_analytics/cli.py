"""CLI entry point for Claude Code analytics."""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from .analytics.skills import analyze_skills, format_skill_report
from .parser import DEFAULT_TRANSCRIPTS_DIR

app = typer.Typer(
    name="cc-analytics",
    help="Analyze Claude Code transcripts for usage insights.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def skills(
    days: Annotated[
        int | None,
        typer.Option("--days", "-d", help="Only analyze last N days"),
    ] = None,
    transcripts_dir: Annotated[
        Path,
        typer.Option(
            "--transcripts-dir",
            "-t",
            help="Path to transcripts directory",
        ),
    ] = DEFAULT_TRANSCRIPTS_DIR,
) -> None:
    """Analyze skill usage across all sessions."""
    stats = analyze_skills(transcripts_dir, days=days)
    format_skill_report(stats, console)


@app.command()
def summary() -> None:
    """Show overall usage summary (coming soon)."""
    console.print("[yellow]Summary command coming in Phase 2[/yellow]")


@app.command()
def tokens() -> None:
    """Analyze token usage and costs (coming soon)."""
    console.print("[yellow]Token analytics coming in Phase 2[/yellow]")


@app.command()
def tools() -> None:
    """Analyze tool usage patterns (coming soon)."""
    console.print("[yellow]Tool analytics coming in Phase 2[/yellow]")


if __name__ == "__main__":
    app()
