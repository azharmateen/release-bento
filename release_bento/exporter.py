"""Export bento cards: SVG, PNG (via cairosvg), markdown embed snippet."""

from __future__ import annotations

import os
from typing import Optional


def export_svg(svg_content: str, output_path: str) -> str:
    """Save SVG content to a file."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w") as f:
        f.write(svg_content)
    return output_path


def export_png(svg_content: str, output_path: str, scale: float = 2.0) -> Optional[str]:
    """Convert SVG to PNG using cairosvg (if available).

    Returns the output path on success, None if cairosvg is not installed.
    """
    try:
        import cairosvg
    except ImportError:
        return None

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    cairosvg.svg2png(
        bytestring=svg_content.encode("utf-8"),
        write_to=output_path,
        scale=scale,
    )
    return output_path


def generate_markdown_embed(
    svg_path: str,
    png_path: str | None = None,
    version: str = "",
    repo_url: str = "",
) -> str:
    """Generate a markdown snippet for embedding the bento card."""
    image_path = png_path or svg_path
    alt_text = f"Release {version}" if version else "Release"

    lines = [f"## {version}\n" if version else ""]

    if repo_url:
        lines.append(f"[![{alt_text}]({image_path})]({repo_url})")
    else:
        lines.append(f"![{alt_text}]({image_path})")

    lines.append("")

    # HTML version for better sizing
    lines.append("<details><summary>HTML embed</summary>\n")
    if png_path:
        lines.append(f'<img src="{png_path}" alt="{alt_text}" width="600" />')
    else:
        lines.append(f'<img src="{svg_path}" alt="{alt_text}" width="600" />')
    lines.append("\n</details>")

    return "\n".join(lines)


def export_all(
    svg_content: str,
    output_dir: str,
    version: str = "",
    repo_url: str = "",
    png_scale: float = 2.0,
) -> dict[str, str | None]:
    """Export SVG, attempt PNG, and generate markdown.

    Returns dict with paths to all generated files.
    """
    os.makedirs(output_dir, exist_ok=True)

    safe_version = version.replace("/", "-").replace("\\", "-")
    base_name = f"release-{safe_version}" if safe_version else "release"

    svg_path = os.path.join(output_dir, f"{base_name}.svg")
    png_path = os.path.join(output_dir, f"{base_name}.png")
    md_path = os.path.join(output_dir, f"{base_name}.md")

    # Export SVG
    export_svg(svg_content, svg_path)

    # Try PNG
    actual_png = export_png(svg_content, png_path, scale=png_scale)

    # Generate markdown
    md_content = generate_markdown_embed(
        svg_path=f"{base_name}.svg",
        png_path=f"{base_name}.png" if actual_png else None,
        version=version,
        repo_url=repo_url,
    )
    with open(md_path, "w") as f:
        f.write(md_content)

    return {
        "svg": svg_path,
        "png": actual_png,
        "markdown": md_path,
    }
