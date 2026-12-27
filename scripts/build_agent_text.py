#!/usr/bin/env python3
"""Write the plain-text (Markdown) twin of sheets that coding agents are pointed at.

    python scripts/build_agent_text.py            # write <sheet>.txt for every sheet in SHEETS
    python scripts/build_agent_text.py --check    # exit 1 if a twin is missing or stale

The HTML is the only source: never edit the .txt. Agents can curl the twin whole, while fetch tools
often summarize or truncate a long HTML page. Served as .txt because the site build blocks .md.
Run by scripts/build_site.py as a deploy gate. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://cheatsheets.davidveksler.com/"
SHEETS = ["building-browser-worlds.html", "photorealism-blender-threejs.html"]
SKIP = {"script", "style", "button", "form", "nav", "footer", "input", "label"}
VOID = {"img", "br", "input", "meta", "link", "hr"}


class Twin(HTMLParser):
    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=True)
        self.page, self.out, self.buf = page, [], []
        self.on = False       # inside h1/lede header or main
        self.skip = 0
        self.pre = False
        self.lists: list[list] = []
        self.row: list[str] | None = None
        self.head = False
        self.href: list[str] = []
        self.checks = False

    def flush(self, prefix: str = "", gap: bool = True) -> None:
        text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        self.buf = []
        if text:
            self.out.append(prefix + text + ("\n" if gap else ""))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("header", "main"):
            self.on = True
        if not self.on:
            return
        # Checklist labels carry content; every other form control is page furniture.
        if tag == "ul" and a.get("id") == "checks":
            self.checks = True
        if self.skip or a.get("class") == "top" or (tag in SKIP and not (self.checks and tag in ("label", "input"))):
            if tag not in VOID:
                self.skip += 1
            return
        if tag == "pre":
            self.flush()
            self.pre = True
        elif tag in ("h1", "h2", "h3", "p", "figcaption", "summary"):
            self.flush()
        elif tag in ("ul", "ol"):
            self.flush()
            self.lists.append([tag, 0])
        elif tag == "li":
            self.flush(gap=False)
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.buf = []
        elif tag == "thead":
            self.head = True
        elif tag == "img" and a.get("alt"):
            self.buf.append(f"[Image: {a['alt']}] ")
        elif tag == "br":
            self.buf.append(" ")
        elif tag == "a":
            href = a.get("href", "")
            self.href.append("" if href.startswith("#") else urljoin(BASE, href))
        elif tag == "code" and not self.pre:
            self.buf.append("`")

    def handle_endtag(self, tag):
        if not self.on:
            return
        if self.skip:
            self.skip -= tag not in VOID
            return
        if tag in ("h1", "h2", "h3"):
            self.flush("#" * int(tag[1]) + " ")
        elif tag == "pre":
            self.out.append("```\n" + "".join(self.buf).strip("\n") + "\n```\n")
            self.buf, self.pre = [], False
        elif tag == "summary":
            self.flush("#### ")
        elif tag in ("p", "figcaption") and self.row is None:
            self.flush()
        elif tag == "li":
            kind = self.lists[-1]
            kind[1] += 1
            self.flush("- [ ] " if self.checks else f"{kind[1]}. " if kind[0] == "ol" else "- ", gap=False)
        elif tag in ("ul", "ol"):
            self.lists.pop()
            self.checks = False
            self.out.append("")
        elif tag in ("td", "th"):
            self.row.append(re.sub(r"\s+", " ", "".join(self.buf)).strip().replace("|", "\\|"))
            self.buf = []
        elif tag == "tr":
            self.out.append("| " + " | ".join(self.row) + " |")
            if self.head:
                self.out.append("|" + " --- |" * len(self.row))
            self.row = None
        elif tag == "thead":
            self.head = False
        elif tag == "table":
            self.out.append("")
        elif tag == "a":
            href = self.href.pop()
            if href:
                self.buf.append(f" ({href})")
        elif tag == "code" and not self.pre:
            self.buf.append("`")
        elif tag in ("header", "main"):
            self.flush()
            self.on = False

    def handle_data(self, data):
        if self.on and not self.skip:
            self.buf.append(data)


def render(page: str) -> str:
    p = Twin(page)
    p.feed((ROOT / page).read_text(encoding="utf-8"))
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(p.out)).strip()
    return f"Source page: {BASE}{page}\nGenerated from that page. By David Veksler.\n\n{body}\n"


def main() -> int:
    check, bad = "--check" in sys.argv[1:], 0
    for page in SHEETS:
        dest, text = (ROOT / page).with_suffix(".txt"), render(page)
        if check:
            if not dest.is_file() or dest.read_text(encoding="utf-8") != text:
                print(f"build_agent_text: {dest.name} is stale: run python scripts/build_agent_text.py")
                bad = 1
        else:
            dest.write_text(text, encoding="utf-8", newline="\n")
            print(f"build_agent_text: wrote {dest.name} ({len(text.split())} words)")
    return bad


if __name__ == "__main__":
    sys.exit(main())
