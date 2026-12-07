"""Minimal front-matter handling, no YAML library needed."""
from __future__ import annotations

import json

DROP_KEYS = {"date"}  # WordPress publish date; replaced by 'published' + Jinx fields


def split(text: str) -> tuple[list[str], str]:
    """Return (front-matter lines, body). Missing front matter -> ([], text)."""
    if not text.startswith("---"):
        return [], text
    lines = text.split("\n")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "\n".join(lines[i + 1:])
    return [], text


def get_value(fm_lines: list[str], key: str) -> str:
    for line in fm_lines:
        if line.startswith(key + ":"):
            return line.split(":", 1)[1].strip().strip('"')
    return ""


def _drop_keys(fm_lines: list[str], keys: set[str]) -> list[str]:
    """Remove top-level keys (and any indented lines belonging to them)."""
    out, skipping = [], False
    for line in fm_lines:
        is_top_level = line and not line.startswith((" ", "\t", "-"))
        if is_top_level:
            skipping = line.split(":", 1)[0] in keys
        if not skipping:
            out.append(line)
    return out


def _q(value) -> str:
    """Quote strings safely for YAML (JSON strings are valid YAML)."""
    return json.dumps(value, ensure_ascii=False) if isinstance(value, str) else str(value)


def rewrite(text: str, new_fields: dict) -> str:
    """Insert new_fields right after 'title', drop 'date', keep everything else (tags etc.)."""
    fm, body = split(text)
    published = get_value(fm, "date")
    fm = _drop_keys(fm, DROP_KEYS | set(new_fields))

    fields = dict(new_fields)
    if published:
        fields["published"] = published
    added = [f"{k}: {_q(v)}" for k, v in fields.items() if v not in (None, "")]

    title_at = next((i for i, l in enumerate(fm) if l.startswith("title:")), -1)
    fm = fm[:title_at + 1] + added + fm[title_at + 1:]
    return "---\n" + "\n".join(fm) + "\n---\n" + body
