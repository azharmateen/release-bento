"""Analyze commits between git tags: parse conventional commits, extract stats."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Commit:
    """A parsed git commit."""

    hash: str
    message: str
    author: str
    author_email: str
    date: str
    type: str = "other"
    scope: str = ""
    description: str = ""
    is_breaking: bool = False

    @property
    def short_hash(self) -> str:
        return self.hash[:7]


@dataclass
class ReleaseAnalysis:
    """Analysis of commits between two tags."""

    from_tag: str
    to_tag: str
    commits: list[Commit] = field(default_factory=list)
    features: list[Commit] = field(default_factory=list)
    fixes: list[Commit] = field(default_factory=list)
    docs: list[Commit] = field(default_factory=list)
    chores: list[Commit] = field(default_factory=list)
    breaking: list[Commit] = field(default_factory=list)
    other: list[Commit] = field(default_factory=list)
    contributors: list[dict] = field(default_factory=list)
    files_changed: int = 0
    insertions: int = 0
    deletions: int = 0
    total_commits: int = 0

    @property
    def version(self) -> str:
        return self.to_tag


# Conventional commit pattern: type(scope): description
_CONVENTIONAL = re.compile(
    r"^(?P<type>feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(?:\((?P<scope>[^)]+)\))?"
    r"(?P<breaking>!)?"
    r":\s*(?P<description>.+)$",
    re.IGNORECASE,
)


def _run_git(args: list[str], cwd: str | None = None) -> str:
    """Run a git command and return stdout."""
    result = subprocess.run(
        ["git"] + args,
        capture_output=True,
        text=True,
        cwd=cwd,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def list_tags(cwd: str | None = None) -> list[str]:
    """List all tags sorted by version."""
    try:
        output = _run_git(["tag", "--sort=-version:refname"], cwd=cwd)
        return [t.strip() for t in output.split("\n") if t.strip()]
    except RuntimeError:
        return []


def get_previous_tag(tag: str, cwd: str | None = None) -> str | None:
    """Get the tag before the given tag."""
    tags = list_tags(cwd=cwd)
    try:
        idx = tags.index(tag)
        if idx + 1 < len(tags):
            return tags[idx + 1]
    except ValueError:
        pass
    return None


def analyze_release(
    to_tag: str,
    from_tag: str | None = None,
    cwd: str | None = None,
) -> ReleaseAnalysis:
    """Analyze commits between two tags."""
    if from_tag is None:
        from_tag = get_previous_tag(to_tag, cwd=cwd)

    # Build git log range
    if from_tag:
        commit_range = f"{from_tag}..{to_tag}"
    else:
        commit_range = to_tag

    # Get commits
    log_format = "%H|%s|%an|%ae|%aI"
    try:
        output = _run_git(
            ["log", commit_range, f"--pretty=format:{log_format}"],
            cwd=cwd,
        )
    except RuntimeError:
        output = ""

    commits = []
    for line in output.split("\n"):
        line = line.strip()
        if not line:
            continue
        parts = line.split("|", 4)
        if len(parts) < 5:
            continue

        commit_hash, message, author, email, date = parts
        commit = _parse_commit(commit_hash, message, author, email, date)
        commits.append(commit)

    # Get diffstat
    files_changed = 0
    insertions = 0
    deletions = 0
    try:
        stat_output = _run_git(
            ["diff", "--shortstat", commit_range],
            cwd=cwd,
        )
        files_match = re.search(r"(\d+) files? changed", stat_output)
        ins_match = re.search(r"(\d+) insertions?", stat_output)
        del_match = re.search(r"(\d+) deletions?", stat_output)
        if files_match:
            files_changed = int(files_match.group(1))
        if ins_match:
            insertions = int(ins_match.group(1))
        if del_match:
            deletions = int(del_match.group(1))
    except RuntimeError:
        pass

    # Categorize commits
    analysis = ReleaseAnalysis(
        from_tag=from_tag or "initial",
        to_tag=to_tag,
        commits=commits,
        total_commits=len(commits),
        files_changed=files_changed,
        insertions=insertions,
        deletions=deletions,
    )

    for commit in commits:
        if commit.is_breaking:
            analysis.breaking.append(commit)
        if commit.type == "feat":
            analysis.features.append(commit)
        elif commit.type == "fix":
            analysis.fixes.append(commit)
        elif commit.type == "docs":
            analysis.docs.append(commit)
        elif commit.type in ("chore", "build", "ci", "style", "refactor", "perf", "test"):
            analysis.chores.append(commit)
        else:
            analysis.other.append(commit)

    # Extract unique contributors
    seen = set()
    contributors = []
    for commit in commits:
        if commit.author_email not in seen:
            seen.add(commit.author_email)
            contributors.append({
                "name": commit.author,
                "email": commit.author_email,
                "commits": sum(1 for c in commits if c.author_email == commit.author_email),
            })
    analysis.contributors = sorted(contributors, key=lambda c: c["commits"], reverse=True)

    return analysis


def _parse_commit(
    commit_hash: str,
    message: str,
    author: str,
    email: str,
    date: str,
) -> Commit:
    """Parse a commit message into a Commit object."""
    match = _CONVENTIONAL.match(message)
    if match:
        return Commit(
            hash=commit_hash,
            message=message,
            author=author,
            author_email=email,
            date=date,
            type=match.group("type").lower(),
            scope=match.group("scope") or "",
            description=match.group("description"),
            is_breaking=bool(match.group("breaking")),
        )

    # Check for BREAKING CHANGE in message
    is_breaking = "BREAKING CHANGE" in message.upper() or "BREAKING:" in message.upper()

    return Commit(
        hash=commit_hash,
        message=message,
        author=author,
        author_email=email,
        date=date,
        type="other",
        description=message,
        is_breaking=is_breaking,
    )
