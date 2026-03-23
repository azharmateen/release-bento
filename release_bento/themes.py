"""Themes for bento card rendering."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Theme:
    """Color theme for bento card."""

    name: str
    bg: str  # Background color
    fg: str  # Primary text color
    fg_secondary: str  # Secondary/muted text
    accent: str  # Accent color (badges, highlights)
    card_bg: str  # Card/cell background
    card_border: str  # Card border color
    feat_color: str  # Feature items color
    fix_color: str  # Fix items color
    breaking_color: str  # Breaking changes color
    stat_color: str  # Stats number color
    contributor_ring: str  # Contributor avatar ring


# Built-in themes
GITHUB_DARK = Theme(
    name="GitHub Dark",
    bg="#0d1117",
    fg="#c9d1d9",
    fg_secondary="#8b949e",
    accent="#58a6ff",
    card_bg="#161b22",
    card_border="#30363d",
    feat_color="#3fb950",
    fix_color="#f0883e",
    breaking_color="#f85149",
    stat_color="#58a6ff",
    contributor_ring="#58a6ff",
)

VERCEL = Theme(
    name="Vercel",
    bg="#000000",
    fg="#ededed",
    fg_secondary="#888888",
    accent="#0070f3",
    card_bg="#111111",
    card_border="#333333",
    feat_color="#0070f3",
    fix_color="#f5a623",
    breaking_color="#ee0000",
    stat_color="#0070f3",
    contributor_ring="#0070f3",
)

LINEAR = Theme(
    name="Linear",
    bg="#1a1a2e",
    fg="#e0e0ff",
    fg_secondary="#8888aa",
    accent="#5e6ad2",
    card_bg="#222244",
    card_border="#333366",
    feat_color="#5e6ad2",
    fix_color="#e5a158",
    breaking_color="#e5484d",
    stat_color="#5e6ad2",
    contributor_ring="#5e6ad2",
)

STRIPE = Theme(
    name="Stripe",
    bg="#0a2540",
    fg="#ffffff",
    fg_secondary="#adbdcc",
    accent="#635bff",
    card_bg="#0f3058",
    card_border="#1a4070",
    feat_color="#635bff",
    fix_color="#ffbb00",
    breaking_color="#ff5050",
    stat_color="#00d4ff",
    contributor_ring="#635bff",
)

GITHUB_LIGHT = Theme(
    name="GitHub Light",
    bg="#ffffff",
    fg="#24292f",
    fg_secondary="#656d76",
    accent="#0969da",
    card_bg="#f6f8fa",
    card_border="#d0d7de",
    feat_color="#1a7f37",
    fix_color="#bf8700",
    breaking_color="#cf222e",
    stat_color="#0969da",
    contributor_ring="#0969da",
)

THEMES: dict[str, Theme] = {
    "github-dark": GITHUB_DARK,
    "vercel": VERCEL,
    "linear": LINEAR,
    "stripe": STRIPE,
    "github-light": GITHUB_LIGHT,
}


def get_theme(name: str) -> Theme:
    """Get a theme by name, defaulting to github-dark."""
    return THEMES.get(name.lower(), GITHUB_DARK)


def custom_theme(
    bg: str,
    fg: str,
    accent: str,
    card_bg: str | None = None,
) -> Theme:
    """Create a custom theme from user-provided colors."""
    return Theme(
        name="Custom",
        bg=bg,
        fg=fg,
        fg_secondary=_mute_color(fg),
        accent=accent,
        card_bg=card_bg or _darken(bg, 0.1),
        card_border=_lighten(bg, 0.15),
        feat_color=accent,
        fix_color="#f0883e",
        breaking_color="#f85149",
        stat_color=accent,
        contributor_ring=accent,
    )


def _mute_color(hex_color: str) -> str:
    """Create a muted version of a color."""
    r, g, b = _hex_to_rgb(hex_color)
    r = int(r * 0.6)
    g = int(g * 0.6)
    b = int(b * 0.6)
    return f"#{r:02x}{g:02x}{b:02x}"


def _darken(hex_color: str, amount: float) -> str:
    r, g, b = _hex_to_rgb(hex_color)
    r = max(0, int(r * (1 - amount)))
    g = max(0, int(g * (1 - amount)))
    b = max(0, int(b * (1 - amount)))
    return f"#{r:02x}{g:02x}{b:02x}"


def _lighten(hex_color: str, amount: float) -> str:
    r, g, b = _hex_to_rgb(hex_color)
    r = min(255, int(r + (255 - r) * amount))
    g = min(255, int(g + (255 - g) * amount))
    b = min(255, int(b + (255 - b) * amount))
    return f"#{r:02x}{g:02x}{b:02x}"


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
