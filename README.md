# Jinx Navigator Archive

The complete article archive from **JinxNavigator.com**, a podcast and website working through *The Jinx*, the magic and mentalism newsletter Theodore Annemann published from 1934 to 1941.

This archive holds **979 articles** across all **151 regular issues** and **9 special issues**, each with its images. It needs no database, no WordPress, and no hosting: it's just folders of text files and pictures.

---

## How to read it

Start with **[issues/README.md](issues/README.md)**, a list of every issue in order. Each issue folder has its own README listing its articles. Click any article's `index.md` and GitHub displays it as a formatted page.

To download everything, click the green **Code** button above, then **Download ZIP**.

---

## How it's organized

```
issues/
├── README.md                          ← master list of all issues
├── 001-1934/
│   ├── README.md                      ← that issue's articles, in order
│   └── 04-two-papers-and-a-spectator/
│       ├── index.md                   ← the article
│       └── images/
├── 009-1935/
├── 009.5-1935-summer-extra/           ← special issues use x.5 numbers,
├── 010-1935/                             so they sort chronologically
└── ...
tools/                                 ← the scripts that built this archive
```

Each article starts with a block of data (front matter) that tools and websites can read:

```yaml
---
title: "Two Papers and a Spectator"
issue: 1                        # 9.5 etc. for special issues
special_issue_title: ""         # e.g. "Summer Extra" for specials
jinx_year: 1934
article_number: 4               # position within the issue
article_id: 4
jinx_author: "Theodore Annemann"
original_url: "https://jinxnavigator.com/..."
published: "2025-10-12"         # date posted on JinxNavigator.com
tags:
  - "Billet"
---
```

---

## Turning it back into a website

The articles are standard Markdown with YAML front matter, so most static site generators (Hugo, Jekyll, Eleventy, Astro) can publish them with little or no changes. GitHub Pages or Cloudflare Pages can host the result for free. Use `original_url` to set up redirects so old links keep working.

## Rebuilding the archive

`tools/build_archive.py` rebuilds this layout from a WordPress export (Tools → Export) after it has been converted with [`wordpress-export-to-markdown`](https://github.com/lonekorean/wordpress-export-to-markdown) (one folder per post, all images saved). It needs Python 3 and nothing else:

```
python3 tools/build_archive.py <export.xml> <converted-output-folder> <archive-folder>
```

---

## License

- *The Jinx* is in the public domain.
- Everything else in this archive (commentary, transcription, editing, organization) is licensed under **CC BY 4.0**: you may copy, republish and adapt it, including commercially, as long as you credit JinxNavigator.com. See [LICENSE-CONTENT.md](LICENSE-CONTENT.md).
- The scripts in `tools/` are MIT licensed. See [LICENSE](LICENSE).

## Contact

Jay Jennings outlawgametools@gmail.com

*This archive is meant to stay available with no upkeep. If JinxNavigator.com goes away, this is its permanent home.*
