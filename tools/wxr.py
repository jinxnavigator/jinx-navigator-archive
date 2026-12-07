"""Read Jinx article metadata straight from a WordPress WXR export."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from urllib.parse import unquote


@dataclass
class Article:
    slug: str
    title: str
    link: str
    post_type: str
    status: str
    meta: dict = field(default_factory=dict)

    @property
    def issue(self) -> int | float | None:
        """Regular issues are whole numbers; specials are x.5 (e.g. 9.5)."""
        return _to_number(self.meta.get("jinx_issue"))

    @property
    def special_title(self) -> str:
        return (self.meta.get("jinx_specialissuetitle") or "").strip()

    @property
    def year(self) -> int | None:
        return _to_int(self.meta.get("jinx_date"))

    @property
    def article_number(self) -> int | None:
        return _to_int(self.meta.get("jinx_articlenumber"))

    @property
    def article_id(self) -> int | None:
        return _to_int(self.meta.get("jinx_articleid"))

    @property
    def author(self) -> str:
        return (self.meta.get("jinx_author") or "").strip()


def _to_int(value):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _to_number(value):
    try:
        n = float(str(value).strip())
    except (TypeError, ValueError):
        return None
    return int(n) if n.is_integer() else n


def _local(tag: str) -> str:
    """Strip the XML namespace, so any WXR version (1.1, 1.2, ...) works."""
    return tag.rsplit("}", 1)[-1]


def _child_text(elem, name: str) -> str:
    for child in elem:
        if _local(child.tag) == name:
            return (child.text or "").strip()
    return ""


def read_articles(xml_path: str) -> list[Article]:
    """Return every item in the export, with its wp:postmeta as a dict."""
    tree = ET.parse(xml_path)
    articles = []
    for item in tree.iter("item"):
        meta = {}
        for child in item:
            if _local(child.tag) == "postmeta":
                key = _child_text(child, "meta_key")
                if key and not key.startswith("_"):  # skip plugin internals (ratings etc.)
                    meta[key] = _child_text(child, "meta_value")
        articles.append(Article(
            slug=unquote(_child_text(item, "post_name")),
            title=_child_text(item, "title"),
            link=_child_text(item, "link"),
            post_type=_child_text(item, "post_type"),
            status=_child_text(item, "status"),
            meta=meta,
        ))
    return articles
