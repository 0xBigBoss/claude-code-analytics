"""Skill usage analytics."""

from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime, timedelta
from pathlib import Path

from rich.console import Console
from rich.table import Table

from ..models import ProjectPath, SkillName, SkillStats, SkillUsage
from ..parser import (
    DEFAULT_TRANSCRIPTS_DIR,
    extract_skill_usages,
    parse_all_transcripts,
)


def analyze_skills(
    transcripts_dir: Path = DEFAULT_TRANSCRIPTS_DIR,
    days: int | None = None,
) -> list[SkillStats]:
    """Analyze skill usage across all transcripts.

    Args:
        transcripts_dir: Directory containing transcript files.
        days: If provided, only include usage from the last N days.

    Returns:
        List of SkillStats sorted by total_uses descending.
    """
    cutoff = None
    if days is not None:
        cutoff = datetime.now().astimezone() - timedelta(days=days)

    # Collect all skill usages
    usages: list[SkillUsage] = []
    messages = parse_all_transcripts(transcripts_dir)
    for usage in extract_skill_usages(messages):
        if cutoff is None or usage.timestamp >= cutoff:
            usages.append(usage)

    return aggregate_skill_stats(usages)


def aggregate_skill_stats(usages: Iterable[SkillUsage]) -> list[SkillStats]:
    """Aggregate skill usages into statistics.

    Args:
        usages: Iterable of SkillUsage records.

    Returns:
        List of SkillStats sorted by total_uses descending.
    """
    # Group by skill name
    by_skill: dict[SkillName, list[SkillUsage]] = defaultdict(list)
    for usage in usages:
        by_skill[usage.skill_name].append(usage)

    # Build stats
    stats: list[SkillStats] = []
    for skill_name, skill_usages in by_skill.items():
        projects: set[ProjectPath] = set()
        timestamps: list[datetime] = []

        for usage in skill_usages:
            projects.add(usage.project_path)
            timestamps.append(usage.timestamp)

        stats.append(
            SkillStats(
                skill_name=skill_name,
                total_uses=len(skill_usages),
                projects=frozenset(projects),
                first_used=min(timestamps) if timestamps else None,
                last_used=max(timestamps) if timestamps else None,
            )
        )

    # Sort by usage count descending
    stats.sort(key=lambda s: s.total_uses, reverse=True)
    return stats


def format_skill_report(
    stats: list[SkillStats],
    console: Console | None = None,
) -> None:
    """Print a formatted skill usage report to the console.

    Args:
        stats: List of SkillStats to display.
        console: Rich console for output (defaults to new Console).
    """
    if console is None:
        console = Console()

    if not stats:
        console.print("[yellow]No skill usage found.[/yellow]")
        return

    # Summary
    total_uses = sum(s.total_uses for s in stats)
    unique_skills = len(stats)

    console.print()
    console.print("[bold]Skill Usage Report[/bold]")
    console.print(f"Total invocations: {total_uses}")
    console.print(f"Unique skills: {unique_skills}")
    console.print()

    # Table
    table = Table(show_header=True, header_style="bold")
    table.add_column("Skill", style="cyan")
    table.add_column("Uses", justify="right")
    table.add_column("Bar", justify="left")
    table.add_column("Projects", justify="right")

    max_uses = stats[0].total_uses if stats else 1
    bar_width = 20

    for skill_stat in stats:
        bar_length = int((skill_stat.total_uses / max_uses) * bar_width)
        bar = "[green]" + "█" * bar_length + "[/green]"

        table.add_row(
            str(skill_stat.skill_name),
            str(skill_stat.total_uses),
            bar,
            str(len(skill_stat.projects)),
        )

    console.print(table)
