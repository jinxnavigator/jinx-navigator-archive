#!/usr/bin/env python3
"""
Reorganize wordpress-export-to-markdown output into the Jinx archive layout.

    python3 build_archive.py <export.xml> <output-dir> <archive-dir>

Non-destructive: copies into <archive-dir>, never touches <output-dir>.
Safe to re-run; <archive-dir>/issues and /other are rebuilt each time.
"""
from __future__ import annotations

import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

import frontmatter
from wxr import read_articles

def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def issue_folder(a) -> str:
    """001-1934, or 009.5-1935-summer-extra for specials (sorts between 009 and 010)."""
    whole = int(a.issue)
    number = f"{whole:03d}" if a.issue == whole else f"{whole:03d}{str(a.issue)[len(str(whole)):]}"
    name = f"{number}-{a.year or 'unknown'}"
    special = slugify(a.special_title)
    return f"{name}-{special}" if special else name


def issue_heading(a) -> str:
    year = f" ({a.year})" if a.year else ""
    if a.special_title:
        return f"The Jinx — {a.special_title} (No. {a.issue}){year}"
    return f"The Jinx No. {a.issue}{year}"


def find_post_folders(output_dir: Path) -> dict[str, Path]:
    """Map folder name (slug) -> folder, for every folder holding an index.md."""
    return {p.parent.name: p.parent for p in output_dir.rglob("index.md")}

def main(xml_path: str, output_dir: str, archive_dir: str) -> None:
    output, archive = Path(output_dir), Path(archive_dir)
    for sub in ("issues", "other"):
        shutil.rmtree(archive / sub, ignore_errors=True)

    folders = find_post_folders(output)
    # Any post type (post, page, jinx_article, ...) except media and menus.
    articles = [a for a in read_articles(xml_path)
                if a.status == "publish" and a.post_type not in ("attachment", "nav_menu_item")]

    by_issue = defaultdict(list)
    used, missing, no_issue = set(), [], []

    for a in articles:
        src = folders.get(a.slug)
        if src is None:
            missing.append(a)
            continue
        used.add(a.slug)

        if a.issue is None:
            no_issue.append(a)
            dest = archive / "other" / a.slug
        else:
            issue_dir = issue_folder(a)
            num = f"{a.article_number:02d}-" if a.article_number is not None else ""
            dest = archive / "issues" / issue_dir / f"{num}{slugify(a.title) or a.slug}"
            by_issue[(a.issue, issue_dir)].append((a, dest.name))

        shutil.copytree(src, dest)
        md = dest / "index.md"
        md.write_text(frontmatter.rewrite(md.read_text(encoding="utf-8"), {
            "issue": a.issue,
            "special_issue_title": a.special_title,
            "jinx_year": a.year,
            "article_number": a.article_number,
            "article_id": a.article_id,
            "jinx_author": a.author,
            "original_url": a.link,
        }), encoding="utf-8")

    write_issue_readmes(archive, by_issue)
    write_index(archive, by_issue)

    leftovers = sorted(set(folders) - used)
    print(f"Articles placed in issues: {sum(len(v) for v in by_issue.values())}")
    print(f"Issues:                    {len(by_issue)}")
    print(f"No jinx_issue (-> other/): {len(no_issue)}")
    report("In XML but no exported folder", [f"{a.slug}  ({a.title})" for a in missing])
    report("Exported folder not in XML (skipped)", leftovers)

def write_issue_readmes(archive: Path, by_issue) -> None:
    for (issue, issue_dir), items in by_issue.items():
        items.sort(key=lambda x: (x[0].article_number is None, x[0].article_number or 0))
        lines = [f"# {issue_heading(items[0][0])}", ""]
        for a, folder in items:
            by = f" — {a.author}" if a.author else ""
            lines.append(f"{a.article_number or '-'}. [{a.title}]({folder}/index.md){by}")
        (archive / "issues" / issue_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

def write_index(archive: Path, by_issue) -> None:
    (archive / "issues").mkdir(parents=True, exist_ok=True)
    lines = ["# Issues", ""]
    for (issue, issue_dir), items in sorted(by_issue.items()):
        lines.append(f"- [{issue_heading(items[0][0]).replace('The Jinx ', '').lstrip('— ')}]({issue_dir}/README.md) — {len(items)} articles")
    (archive / "issues" / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

def report(label: str, rows: list[str]) -> None:
    if rows:
        print(f"\n{label}: {len(rows)}")
        for r in rows[:25]:
            print(f"  {r}")
        if len(rows) > 25:
            print(f"  ...and {len(rows) - 25} more")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
