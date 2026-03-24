# release-bento

[![Built with Claude Code](https://img.shields.io/badge/Built%20with-Claude%20Code-blue?logo=anthropic&logoColor=white)](https://claude.ai/code)


Turn git release tags into stunning bento-box graphics for social media.

Analyze commits between tags, categorize them (features, fixes, breaking changes), and render a beautiful SVG bento card showing everything at a glance.

## Install

```bash
pip install release-bento

# For PNG export (optional)
pip install release-bento[png]
```

## Quick Start

```bash
# Generate a bento card for a release tag
release-bento generate v1.2.0

# Specify tag range
release-bento generate --from v1.1.0 --to v1.2.0

# Choose a theme
release-bento generate v1.2.0 --theme stripe
```

## Themes

| Theme | Style |
|-------|-------|
| `github-dark` | Dark GitHub-inspired (default) |
| `vercel` | Pure black, minimal |
| `linear` | Deep purple tones |
| `stripe` | Deep navy with purple accents |
| `github-light` | Light mode GitHub |

```bash
release-bento list-themes
```

Custom colors:
```bash
release-bento generate v1.0.0 --bg '#1a1a2e' --fg '#eee' --accent '#e94560'
```

## What It Analyzes

- **Conventional Commits**: `feat:`, `fix:`, `docs:`, `chore:`, etc.
- **Breaking Changes**: `feat!:` or `BREAKING CHANGE` in message
- **Contributors**: Unique authors with commit counts
- **Stats**: Files changed, insertions/deletions, commit count

## Bento Grid Layout

The card arranges data into a responsive bento grid:

```
+------------------+----------+
|  v1.2.0          | Features |
|  12 commits      |          |
+----------+-------+----------+
| Bug Fixes | Contributors | Stats |
+----------+--------------+-------+
```

## Output Formats

- **SVG**: Always generated, scalable vector
- **PNG**: Via cairosvg (install with `pip install cairosvg`)
- **Markdown**: Embed snippet for README/docs

## CLI Commands

```bash
release-bento generate TAG          # Generate bento card
release-bento list-themes           # Show available themes
release-bento tags                  # List git tags
```

## Options

```
--from TAG          Starting tag (auto-detects previous)
--theme, -t NAME    Color theme
--output, -o DIR    Output directory
--width             Card width (default: 1200)
--height            Card height (default: 630)
--bg/--fg/--accent  Custom colors (hex)
--repo, -r DIR      Git repository path
--repo-url URL      URL for markdown links
```

## License

MIT
