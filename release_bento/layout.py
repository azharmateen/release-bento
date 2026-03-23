"""Bento grid layout engine: arrange release items in grid cells."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CellType(str, Enum):
    VERSION = "version"
    FEATURES = "features"
    FIXES = "fixes"
    CONTRIBUTORS = "contributors"
    STATS = "stats"
    BREAKING = "breaking"


@dataclass
class BentoCell:
    """A single cell in the bento grid."""

    cell_type: CellType
    title: str
    items: list[str] = field(default_factory=list)
    icon: str = ""
    number: int | str = 0
    subtitle: str = ""
    col: int = 0
    row: int = 0
    col_span: int = 1
    row_span: int = 1
    # Resolved pixel positions (set by layout engine)
    x: float = 0
    y: float = 0
    width: float = 0
    height: float = 0


@dataclass
class BentoGrid:
    """The complete bento grid layout."""

    cells: list[BentoCell] = field(default_factory=list)
    total_width: int = 1200
    total_height: int = 630
    padding: int = 16
    gap: int = 12
    cols: int = 3
    rows: int = 2
    title: str = ""


class LayoutEngine:
    """Arranges release data into a bento grid."""

    def __init__(
        self,
        width: int = 1200,
        height: int = 630,
        padding: int = 20,
        gap: int = 12,
    ) -> None:
        self.width = width
        self.height = height
        self.padding = padding
        self.gap = gap

    def build(self, analysis: Any) -> BentoGrid:
        """Build a bento grid from release analysis."""
        cells: list[BentoCell] = []

        # Always include version badge (top-left, wide)
        version_cell = BentoCell(
            cell_type=CellType.VERSION,
            title=analysis.to_tag,
            subtitle=f"{analysis.total_commits} commits from {analysis.from_tag}",
            icon="tag",
        )
        cells.append(version_cell)

        # Features
        if analysis.features:
            feat_items = [c.description or c.message for c in analysis.features[:6]]
            cells.append(
                BentoCell(
                    cell_type=CellType.FEATURES,
                    title="Features",
                    items=feat_items,
                    icon="star",
                    number=len(analysis.features),
                )
            )

        # Fixes
        if analysis.fixes:
            fix_items = [c.description or c.message for c in analysis.fixes[:6]]
            cells.append(
                BentoCell(
                    cell_type=CellType.FIXES,
                    title="Bug Fixes",
                    items=fix_items,
                    icon="wrench",
                    number=len(analysis.fixes),
                )
            )

        # Breaking changes
        if analysis.breaking:
            breaking_items = [c.description or c.message for c in analysis.breaking[:4]]
            cells.append(
                BentoCell(
                    cell_type=CellType.BREAKING,
                    title="Breaking Changes",
                    items=breaking_items,
                    icon="warning",
                    number=len(analysis.breaking),
                )
            )

        # Contributors
        if analysis.contributors:
            contrib_items = [
                f"{c['name']} ({c['commits']})" for c in analysis.contributors[:8]
            ]
            cells.append(
                BentoCell(
                    cell_type=CellType.CONTRIBUTORS,
                    title="Contributors",
                    items=contrib_items,
                    icon="people",
                    number=len(analysis.contributors),
                )
            )

        # Stats
        cells.append(
            BentoCell(
                cell_type=CellType.STATS,
                title="Stats",
                items=[
                    f"{analysis.total_commits} commits",
                    f"{analysis.files_changed} files changed",
                    f"+{analysis.insertions} / -{analysis.deletions}",
                ],
                icon="chart",
                number=analysis.total_commits,
            )
        )

        # Assign grid positions based on number of cells
        grid = self._assign_positions(cells)
        return grid

    def _assign_positions(self, cells: list[BentoCell]) -> BentoGrid:
        """Assign grid positions and pixel coordinates to cells."""
        n = len(cells)

        if n <= 3:
            cols, rows = 3, 1
        elif n <= 4:
            cols, rows = 2, 2
        elif n <= 6:
            cols, rows = 3, 2
        else:
            cols, rows = 3, 3

        grid = BentoGrid(
            cells=cells,
            total_width=self.width,
            total_height=self.height,
            padding=self.padding,
            gap=self.gap,
            cols=cols,
            rows=rows,
        )

        # Calculate cell dimensions
        usable_w = self.width - 2 * self.padding - (cols - 1) * self.gap
        usable_h = self.height - 2 * self.padding - (rows - 1) * self.gap
        cell_w = usable_w / cols
        cell_h = usable_h / rows

        # Assign positions: version badge always spans full width of first row
        grid_positions = []

        if n >= 2:
            # Version badge spans 2 cols in first row (or full width if few cells)
            if n <= 3:
                # First row: version takes 2 cols, one cell takes 1
                grid_positions.append((0, 0, 2, 1))  # version
                if n >= 2:
                    grid_positions.append((2, 0, 1, 1))
                if n >= 3:
                    # Won't fit in row 1, so we need row 2
                    grid_positions.append((0, 1, 3, 1))
            elif n == 4:
                grid_positions.append((0, 0, 1, 1))  # version
                grid_positions.append((1, 0, 1, 1))
                grid_positions.append((0, 1, 1, 1))
                grid_positions.append((1, 1, 1, 1))
            elif n == 5:
                grid_positions.append((0, 0, 1, 1))  # version
                grid_positions.append((1, 0, 1, 1))
                grid_positions.append((2, 0, 1, 1))
                grid_positions.append((0, 1, 2, 1))
                grid_positions.append((2, 1, 1, 1))
            else:  # 6+
                grid_positions.append((0, 0, 1, 1))  # version
                grid_positions.append((1, 0, 1, 1))
                grid_positions.append((2, 0, 1, 1))
                grid_positions.append((0, 1, 1, 1))
                grid_positions.append((1, 1, 1, 1))
                grid_positions.append((2, 1, 1, 1))
                # Any extra cells in row 3
                for i in range(6, n):
                    col_idx = (i - 6) % cols
                    grid_positions.append((col_idx, 2, 1, 1))
        else:
            grid_positions.append((0, 0, cols, rows))

        # Apply positions
        for i, cell in enumerate(cells):
            if i < len(grid_positions):
                gc, gr, cs, rs = grid_positions[i]
            else:
                gc = i % cols
                gr = i // cols
                cs, rs = 1, 1

            cell.col = gc
            cell.row = gr
            cell.col_span = cs
            cell.row_span = rs
            cell.x = self.padding + gc * (cell_w + self.gap)
            cell.y = self.padding + gr * (cell_h + self.gap)
            cell.width = cell_w * cs + self.gap * (cs - 1)
            cell.height = cell_h * rs + self.gap * (rs - 1)

        return grid
