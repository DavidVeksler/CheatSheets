#!/usr/bin/env python3
"""Fetch every sent prospect's hook_url and report links to our site.

Read-only: prints findings; record live links with cold_outreach.py record.
Ledger location follows cold_outreach.py (CHEATSHEETS_OUTREACH_DIR override).
"""
import json
import os
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SITE = "cheatsheets.davidveksler.com"
LINK_RE = re.compile(r"""href\s*=\s*["']([^"']*""" + re.escape(SITE) + r"""[^"']*)""", re.I)
AGENT = "Mozilla/5.0 (compatible; link-check)"


def ledger_path():
    base = os.environ.get("CHEATSHEETS_OUTREACH_DIR")
    root = Path(base) if base else Path.home() / "Projects" / "cheatsheets-outreach"
    return root / "prospects.json"


def check(row):
    request = urllib.request.Request(row["hook_url"], headers={"User-Agent": AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read(3_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return row, [], f"HTTP {error.code}"
    except Exception as error:  # network, TLS, DNS: report and continue
        return row, [], f"{type(error).__name__}: {str(error)[:120]}"
    return row, sorted(set(LINK_RE.findall(body))), None


def main():
    data = json.loads(ledger_path().read_text(encoding="utf-8"))
    rows = data if isinstance(data, list) else data["prospects"]
    sent = [r for r in rows if r.get("outreach", {}).get("sent") and r.get("hook_url")]
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, sent))
    for row, links, error in results:
        known = row["outreach"].get("outcome") == "live"
        if links:
            print(f"{'KNOWN' if known else 'NEW'} {row['id']} {row['hook_url']} -> {', '.join(links)}")
        elif error:
            print(f"UNFETCHED {row['id']} {row['hook_url']} ({error})")
        elif known:
            print(f"MISSING {row['id']} was live, no link found at {row['hook_url']}")
    print(f"checked {len(sent)} sent hook_urls")


if __name__ == "__main__":
    main()
