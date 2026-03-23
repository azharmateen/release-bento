"""SVG renderer: generate beautiful SVG bento cards."""

from __future__ import annotations

import hashlib
from xml.sax.saxutils import escape

from .layout import BentoCell, BentoGrid, CellType
from .themes import Theme

# SVG icon paths (simple, recognizable shapes)
ICONS = {
    "tag": '<path d="M3 2l7 0 5 5 0 7-7 7-5-5z M8 7a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
    "star": '<path d="M10 1l2.5 6H19l-5 4 2 6.5L10 13l-6 4.5 2-6.5-5-4h6.5z" fill="{color}" opacity="0.9"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z" fill="none" stroke="{color}" stroke-width="1.5"/>',
    "warning": '<path d="M10 2L1 18h18L10 2z" fill="none" stroke="{color}" stroke-width="1.5"/><line x1="10" y1="8" x2="10" y2="12" stroke="{color}" stroke-width="1.5"/><circle cx="10" cy="15" r="0.8" fill="{color}"/>',
    "people": '<circle cx="7" cy="6" r="3" fill="none" stroke="{color}" stroke-width="1.5"/><path d="M1 18v-1a5 5 0 0 1 10 0v1" fill="none" stroke="{color}" stroke-width="1.5"/><circle cx="15" cy="6" r="3" fill="none" stroke="{color}" stroke-width="1.5"/><path d="M19 18v-1a4 4 0 0 0-3-3.87" fill="none" stroke="{color}" stroke-width="1.5"/>',
    "chart": '<rect x="2" y="10" width="3" height="8" rx="0.5" fill="{color}" opacity="0.6"/><rect x="7" y="6" width="3" height="12" rx="0.5" fill="{color}" opacity="0.8"/><rect x="12" y="2" width="3" height="16" rx="0.5" fill="{color}"/><rect x="17" y="8" width="3" height="10" rx="0.5" fill="{color}" opacity="0.7"/>',
}


def _render_icon(name: str, x: float, y: float, color: str, size: int = 20) -> str:
    """Render an SVG icon at the given position."""
    icon_svg = ICONS.get(name, "")
    if not icon_svg:
        return ""
    icon_svg = icon_svg.replace("{color}", color)
    return f'<g transform="translate({x},{y}) scale({size/20})">{icon_svg}</g>'


def _string_to_color(s: str) -> str:
    """Generate a deterministic color from a string."""
    h = hashlib.md5(s.encode()).hexdigest()
    r = int(h[0:2], 16)
    g = int(h[2:4], 16)
    b = int(h[4:6], 16)
    # Ensure brightness
    r = max(80, min(220, r))
    g = max(80, min(220, g))
    b = max(80, min(220, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def _truncate(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


class SVGRenderer:
    """Render a BentoGrid as SVG."""

    def __init__(self, theme: Theme) -> None:
        self.theme = theme

    def render(self, grid: BentoGrid) -> str:
        """Render the complete bento card as SVG."""
        t = self.theme
        w = grid.total_width
        h = grid.total_height

        parts: list[str] = []
        parts.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">'
        )

        # Definitions (gradients, fonts)
        parts.append("<defs>")
        parts.append(
            f'<linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" style="stop-color:{t.bg};stop-opacity:1"/>'
            f'<stop offset="100%" style="stop-color:{t.card_bg};stop-opacity:1"/>'
            f"</linearGradient>"
        )
        parts.append(
            "<style>"
            '@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&amp;display=swap");'
            f" text {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }}"
            f" .title {{ font-size: 14px; font-weight: 700; fill: {t.fg}; }}"
            f" .version {{ font-size: 32px; font-weight: 700; fill: {t.accent}; }}"
            f" .subtitle {{ font-size: 12px; font-weight: 400; fill: {t.fg_secondary}; }}"
            f" .item {{ font-size: 12px; font-weight: 400; fill: {t.fg}; }}"
            f" .number {{ font-size: 36px; font-weight: 700; }}"
            f" .label {{ font-size: 11px; font-weight: 600; fill: {t.fg_secondary}; text-transform: uppercase; letter-spacing: 0.05em; }}"
            "</style>"
        )
        parts.append("</defs>")

        # Background
        parts.append(f'<rect width="{w}" height="{h}" rx="16" fill="url(#bg-grad)"/>')

        # Render each cell
        for cell in grid.cells:
            parts.append(self._render_cell(cell))

        parts.append("</svg>")
        return "\n".join(parts)

    def _render_cell(self, cell: BentoCell) -> str:
        """Render a single bento cell."""
        t = self.theme
        x, y, w, h = cell.x, cell.y, cell.width, cell.height
        parts: list[str] = []

        # Cell background with rounded corners
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
            f'fill="{t.card_bg}" stroke="{t.card_border}" stroke-width="1"/>'
        )

        pad = 16

        if cell.cell_type == CellType.VERSION:
            parts.append(self._render_version_cell(cell, x, y, w, h, pad))
        elif cell.cell_type == CellType.FEATURES:
            parts.append(self._render_list_cell(cell, x, y, w, h, pad, t.feat_color))
        elif cell.cell_type == CellType.FIXES:
            parts.append(self._render_list_cell(cell, x, y, w, h, pad, t.fix_color))
        elif cell.cell_type == CellType.BREAKING:
            parts.append(self._render_list_cell(cell, x, y, w, h, pad, t.breaking_color))
        elif cell.cell_type == CellType.CONTRIBUTORS:
            parts.append(self._render_contributors_cell(cell, x, y, w, h, pad))
        elif cell.cell_type == CellType.STATS:
            parts.append(self._render_stats_cell(cell, x, y, w, h, pad))

        return "\n".join(parts)

    def _render_version_cell(
        self, cell: BentoCell, x: float, y: float, w: float, h: float, pad: int
    ) -> str:
        t = self.theme
        parts: list[str] = []

        # Version badge
        badge_w = min(len(cell.title) * 18 + 40, w - 2 * pad)
        badge_h = 44
        badge_x = x + pad
        badge_y = y + pad

        parts.append(
            f'<rect x="{badge_x}" y="{badge_y}" width="{badge_w}" height="{badge_h}" '
            f'rx="8" fill="{t.accent}" opacity="0.15"/>'
        )
        parts.append(
            _render_icon("tag", badge_x + 10, badge_y + 12, t.accent, 20)
        )
        parts.append(
            f'<text x="{badge_x + 36}" y="{badge_y + 30}" class="version">'
            f"{escape(cell.title)}</text>"
        )

        # Subtitle
        if cell.subtitle:
            parts.append(
                f'<text x="{x + pad}" y="{y + pad + badge_h + 20}" class="subtitle">'
                f"{escape(cell.subtitle)}</text>"
            )

        return "\n".join(parts)

    def _render_list_cell(
        self,
        cell: BentoCell,
        x: float,
        y: float,
        w: float,
        h: float,
        pad: int,
        color: str,
    ) -> str:
        t = self.theme
        parts: list[str] = []

        # Icon + title + count
        parts.append(_render_icon(cell.icon, x + pad, y + pad, color, 18))
        parts.append(
            f'<text x="{x + pad + 24}" y="{y + pad + 14}" class="title">'
            f"{escape(cell.title)}</text>"
        )
        # Count badge
        count_str = str(cell.number)
        count_w = len(count_str) * 8 + 16
        count_x = x + w - pad - count_w
        parts.append(
            f'<rect x="{count_x}" y="{y + pad}" width="{count_w}" height="22" '
            f'rx="11" fill="{color}" opacity="0.2"/>'
        )
        parts.append(
            f'<text x="{count_x + count_w / 2}" y="{y + pad + 15}" '
            f'text-anchor="middle" font-size="12" font-weight="600" fill="{color}">'
            f"{count_str}</text>"
        )

        # Items list
        max_chars = max(20, int((w - 2 * pad) / 7))
        line_y = y + pad + 36
        line_height = 18
        for item in cell.items:
            if line_y + line_height > y + h - pad:
                break
            # Bullet
            parts.append(
                f'<circle cx="{x + pad + 4}" cy="{line_y - 3}" r="2.5" fill="{color}" opacity="0.6"/>'
            )
            parts.append(
                f'<text x="{x + pad + 14}" y="{line_y}" class="item">'
                f"{escape(_truncate(item, max_chars))}</text>"
            )
            line_y += line_height

        return "\n".join(parts)

    def _render_contributors_cell(
        self, cell: BentoCell, x: float, y: float, w: float, h: float, pad: int
    ) -> str:
        t = self.theme
        parts: list[str] = []

        # Title
        parts.append(_render_icon(cell.icon, x + pad, y + pad, t.contributor_ring, 18))
        parts.append(
            f'<text x="{x + pad + 24}" y="{y + pad + 14}" class="title">'
            f"{escape(cell.title)}</text>"
        )

        # Avatar circles
        avatar_size = 32
        avatar_gap = 8
        start_x = x + pad
        start_y = y + pad + 32
        max_per_row = max(1, int((w - 2 * pad) / (avatar_size + avatar_gap)))

        for i, item in enumerate(cell.items):
            if i >= 8:
                break
            row = i // max_per_row
            col = i % max_per_row
            cx = start_x + col * (avatar_size + avatar_gap) + avatar_size / 2
            cy = start_y + row * (avatar_size + avatar_gap + 4) + avatar_size / 2

            if cy + avatar_size / 2 > y + h - pad:
                break

            name = item.split("(")[0].strip()
            color = _string_to_color(name)

            # Circle with ring
            parts.append(
                f'<circle cx="{cx}" cy="{cy}" r="{avatar_size / 2}" '
                f'fill="{color}" opacity="0.3"/>'
            )
            parts.append(
                f'<circle cx="{cx}" cy="{cy}" r="{avatar_size / 2}" '
                f'fill="none" stroke="{t.contributor_ring}" stroke-width="2"/>'
            )
            # Initials
            initials = "".join(w[0].upper() for w in name.split()[:2]) or "?"
            parts.append(
                f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" '
                f'font-size="11" font-weight="600" fill="{t.fg}">{escape(initials)}</text>'
            )

        return "\n".join(parts)

    def _render_stats_cell(
        self, cell: BentoCell, x: float, y: float, w: float, h: float, pad: int
    ) -> str:
        t = self.theme
        parts: list[str] = []

        # Icon + title
        parts.append(_render_icon(cell.icon, x + pad, y + pad, t.stat_color, 18))
        parts.append(
            f'<text x="{x + pad + 24}" y="{y + pad + 14}" class="title">'
            f"{escape(cell.title)}</text>"
        )

        # Big number
        parts.append(
            f'<text x="{x + pad}" y="{y + pad + 56}" class="number" fill="{t.stat_color}">'
            f"{cell.number}</text>"
        )
        parts.append(
            f'<text x="{x + pad}" y="{y + pad + 72}" class="label">commits</text>'
        )

        # Stat items
        line_y = y + pad + 96
        for item in cell.items:
            if line_y > y + h - pad:
                break
            parts.append(
                f'<text x="{x + pad}" y="{line_y}" class="item">{escape(item)}</text>'
            )
            line_y += 18

        return "\n".join(parts)
