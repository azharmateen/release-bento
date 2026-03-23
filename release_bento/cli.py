"""Click CLI for release-bento."""

from __future__ import annotations

import os

import click
from rich.console import Console
from rich.table import Table

from .exporter import export_all
from .git_analyzer import analyze_release, list_tags
from .layout import LayoutEngine
from .renderer import SVGRenderer
from .themes import THEMES, Theme, custom_theme, get_theme

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """release-bento: Turn git release tags into stunning bento-box graphics."""
    pass


@cli.command()
@click.argument("tag")
@click.option("--from", "from_tag", default=None, help="Starting tag (default: auto-detect previous)")
@click.option("--to", "to_tag", default=None, help="Ending tag (overrides TAG argument)")
@click.option("--theme", "-t", default="github-dark",
              help=f"Theme: {', '.join(THEMES.keys())}")
@click.option("--output", "-o", default=".", help="Output directory (default: current)")
@click.option("--width", default=1200, help="Card width in pixels")
@click.option("--height", default=630, help="Card height in pixels")
@click.option("--bg", default=None, help="Custom background color (hex)")
@click.option("--fg", default=None, help="Custom foreground color (hex)")
@click.option("--accent", default=None, help="Custom accent color (hex)")
@click.option("--repo", "-r", default=None, help="Repository directory (default: current)")
@click.option("--repo-url", default="", help="Repository URL for markdown links")
@click.option("--png-scale", default=2.0, help="PNG scale factor (default: 2.0)")
def generate(
    tag: str,
    from_tag: str | None,
    to_tag: str | None,
    theme: str,
    output: str,
    width: int,
    height: int,
    bg: str | None,
    fg: str | None,
    accent: str | None,
    repo: str | None,
    repo_url: str,
    png_scale: float,
) -> None:
    """Generate a bento card for a release tag.

    Examples:
        release-bento generate v1.2.0
        release-bento generate v1.2.0 --from v1.1.0
        release-bento generate v2.0.0 --theme stripe
    """
    actual_to = to_tag or tag

    console.print(f"[bold]Analyzing release: {actual_to}[/bold]")

    try:
        analysis = analyze_release(actual_to, from_tag=from_tag, cwd=repo)
    except RuntimeError as e:
        console.print(f"[red]Git error: {e}[/red]")
        raise SystemExit(1)

    console.print(f"  Commits: {analysis.total_commits}")
    console.print(f"  Features: {len(analysis.features)}")
    console.print(f"  Fixes: {len(analysis.fixes)}")
    console.print(f"  Contributors: {len(analysis.contributors)}")
    if analysis.breaking:
        console.print(f"  [red]Breaking changes: {len(analysis.breaking)}[/red]")

    # Select or create theme
    if bg and fg and accent:
        selected_theme = custom_theme(bg, fg, accent)
    else:
        selected_theme = get_theme(theme)

    console.print(f"  Theme: {selected_theme.name}")

    # Build layout
    engine = LayoutEngine(width=width, height=height)
    grid = engine.build(analysis)

    # Render SVG
    renderer = SVGRenderer(selected_theme)
    svg_content = renderer.render(grid)

    # Export
    results = export_all(
        svg_content,
        output_dir=output,
        version=actual_to,
        repo_url=repo_url,
        png_scale=png_scale,
    )

    console.print(f"\n[green]Generated bento card:[/green]")
    console.print(f"  SVG:      [cyan]{results['svg']}[/cyan]")
    if results["png"]:
        console.print(f"  PNG:      [cyan]{results['png']}[/cyan]")
    else:
        console.print(f"  PNG:      [dim](install cairosvg for PNG export)[/dim]")
    console.print(f"  Markdown: [cyan]{results['markdown']}[/cyan]")


@cli.command(name="list-themes")
def list_themes() -> None:
    """Show all available themes with color previews."""
    table = Table(title="Available Themes")
    table.add_column("Name", style="bold")
    table.add_column("Background")
    table.add_column("Foreground")
    table.add_column("Accent")
    table.add_column("Card BG")
    table.add_column("Preview")

    for name, theme in THEMES.items():
        table.add_row(
            name,
            theme.bg,
            theme.fg,
            theme.accent,
            theme.card_bg,
            f"[on {theme.bg}][{theme.accent}] {name} [/{theme.accent}][/on {theme.bg}]",
        )

    console.print(table)
    console.print("\n[dim]Use: release-bento generate TAG --theme NAME[/dim]")
    console.print("[dim]Or custom: release-bento generate TAG --bg '#000' --fg '#fff' --accent '#0ff'[/dim]")


@cli.command()
@click.option("--repo", "-r", default=None, help="Repository directory")
def tags(repo: str | None) -> None:
    """List all git tags in the repository."""
    tag_list = list_tags(cwd=repo)
    if not tag_list:
        console.print("[yellow]No tags found in this repository.[/yellow]")
        return

    table = Table(title="Git Tags")
    table.add_column("#", style="dim", justify="right")
    table.add_column("Tag", style="bold cyan")

    for i, tag in enumerate(tag_list, 1):
        table.add_row(str(i), tag)

    console.print(table)
    console.print(f"\n[dim]Generate a card: release-bento generate {tag_list[0]}[/dim]")


if __name__ == "__main__":
    cli()
