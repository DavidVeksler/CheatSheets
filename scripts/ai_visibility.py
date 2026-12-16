#!/usr/bin/env python3
"""Ask AI answer engines natural questions and record whether they cite this site.

Reads marketing/ai-visibility/questions.json (id, page, question), sends each question to every
engine with web search enabled, and writes dated JSON to the path given on the command line.

    python scripts/ai_visibility.py OUT.json                 full run, about 20 questions x 2 engines
    python scripts/ai_visibility.py OUT.json --limit 1       smoke test
    python scripts/ai_visibility.py OUT.json --engines claude --budget 1.00
    python scripts/ai_visibility.py OUT.json --resume        keep answers already in OUT.json, ask the rest

THIS IS A PROXY, NOT THE CONSUMER APPS. API answers are not identical to chatgpt.com or claude.ai:
the apps add their own system prompts, memory, location, search settings and model routing. Answers
also vary from run to run, so one run is one sample. The "chatgpt" engine is an OpenAI API model
(see ENGINES), not necessarily the one ChatGPT serves. Compare runs made with the same settings.

"cited" means the URL is attached to the answer text as a citation. "retrieved" means the engine's
search returned or consulted the URL, whether or not the answer used it. The engine decides whether
to search, as it does in the apps; an answer given without searching is recorded with searched=false
and cannot cite anything. Claude runs at low effort, which may make it search less often.

Costs money. Spend is estimated from the token and search counts each API returns, times PRICES
below, and no new request starts once --budget could be exceeded. A request that times out may be
billed without being counted.

Keys: OPENAI_API_KEY and ANTHROPIC_API_KEY from the environment, else from .openai.env and
.claude-api.env in --env-dir (default: the folder that contains this repo). Never printed or saved.
Perplexity is not implemented (no API access); it is written to the output as not tested.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import requests

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = ROOT / "marketing" / "ai-visibility" / "questions.json"
SITE = "cheatsheets.davidveksler.com"

# USD per million tokens and per search, from the vendors' pricing pages on 2026-12-15.
PRICES = {
    "gpt-6.1-terra": {"in": 1.0, "cached": 0.05, "out": 5.0, "search": 0.01},
    "chat-latest": {"in": 5.0, "cached": 0.5, "out": 30.0, "search": 0.01},
    "claude-sonnet-5-5": {"in": 2.0, "cached": 0.1, "out": 10.0, "search": 0.01},
}
ENGINES = {
    # Closer to ChatGPT is "chat-latest" (OpenAI: the newest Instant model in ChatGPT), but it cost
    # about $0.23 a question on 2026-12-15, so the default is a cheaper model with the same search tool.
    "chatgpt": {"model": "gpt-6.1-terra", "key": "OPENAI_API_KEY", "file": ".openai.env"},
    "claude": {"model": "claude-sonnet-5-5", "key": "ANTHROPIC_API_KEY", "file": ".claude-api.env"},
}
NOT_TESTED = {"perplexity": "no API access configured; not implemented"}
MAX_SEARCHES = 3
MAX_OUTPUT_TOKENS = 4000
RESERVE = 0.25  # assumed worst-case cost of one request, held back from the budget


class EngineError(Exception):
    """One request failed."""


class EngineDown(EngineError):
    """The engine will refuse every request (bad key, no credit), so stop asking it."""


def load_key(name: str, env_file: Path) -> str | None:
    if os.environ.get(name):
        return os.environ[name]
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            k, sep, v = line.strip().removeprefix("export ").partition("=")
            if sep and k.strip() == name:
                return v.strip().strip("\"'") or None
    return None


def post(url: str, headers: dict, body: dict) -> dict:
    """POST JSON, retrying only responses that mean the request was not served."""
    for attempt in range(4):
        try:
            r = requests.post(url, headers=headers, json=body, timeout=240)
        except requests.RequestException as e:
            raise EngineError(type(e).__name__) from None
        if r.ok:
            return r.json()
        try:
            err = r.json()["error"]
            detail = f"{err.get('code') or err.get('type')}"
            billing = any(w in f"{detail} {err.get('message')}".lower() for w in ("credit", "quota", "billing"))
        except (ValueError, KeyError, AttributeError, TypeError):
            detail, billing = "unreadable error body", False
        if billing or r.status_code in (401, 403):
            raise EngineDown(f"HTTP {r.status_code} {detail}")
        if r.status_code in (429, 503, 529) and attempt < 3:
            time.sleep(15 * (attempt + 1))
            continue
        raise EngineError(f"HTTP {r.status_code} {detail}")
    raise EngineError("retries exhausted")


def price(model: str, fresh: int, cached: int, out: int, searches: int) -> float:
    p = PRICES[model]
    return (fresh * p["in"] + cached * p["cached"] + out * p["out"]) / 1e6 + searches * p["search"]


def ask_chatgpt(question: str, model: str, key: str) -> dict:
    d = post("https://api.openai.com/v1/responses", {"Authorization": f"Bearer {key}"}, {
        "model": model, "input": question, "tools": [{"type": "web_search"}],
        "include": ["web_search_call.action.sources"],
        "max_tool_calls": MAX_SEARCHES, "max_output_tokens": MAX_OUTPUT_TOKENS, "store": False})
    cited, retrieved, calls, chars = [], [], 0, 0
    for item in d.get("output", []):
        if item["type"] == "web_search_call":
            calls += 1
            retrieved += [s["url"] for s in (item.get("action") or {}).get("sources") or [] if s.get("url")]
        elif item["type"] == "message":
            for part in item["content"]:
                chars += len(part.get("text", ""))
                cited += [a["url"] for a in part.get("annotations", []) if a["type"] == "url_citation"]
    u = d["usage"]
    hit = (u.get("input_tokens_details") or {}).get("cached_tokens", 0)
    stop = d["status"] + (f":{d['incomplete_details'].get('reason')}" if d.get("incomplete_details") else "")
    return {"served_model": d["model"], "stop": stop, "searches": calls, "answer_chars": chars,
            "cited": cited, "retrieved": retrieved,
            "input_tokens": u["input_tokens"], "output_tokens": u["output_tokens"],
            "cost_usd": price(model, u["input_tokens"] - hit, hit, u["output_tokens"], calls)}


def ask_claude(question: str, model: str, key: str) -> dict:
    d = post("https://api.anthropic.com/v1/messages",
             {"x-api-key": key, "anthropic-version": "2023-06-01"}, {
                 "model": model, "max_tokens": MAX_OUTPUT_TOKENS, "output_config": {"effort": "low"},
                 "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": MAX_SEARCHES}],
                 "messages": [{"role": "user", "content": question}]})
    cited, retrieved, chars = [], [], 0
    for b in d["content"]:
        if b["type"] == "web_search_tool_result" and isinstance(b["content"], list):
            retrieved += [r["url"] for r in b["content"]]
        elif b["type"] == "text":
            chars += len(b["text"])
            cited += [c["url"] for c in b.get("citations") or [] if c.get("url")]
    u = d["usage"]
    n = (u.get("server_tool_use") or {}).get("web_search_requests", 0)
    hit, wrote = u.get("cache_read_input_tokens") or 0, u.get("cache_creation_input_tokens") or 0
    return {"served_model": d["model"], "stop": d["stop_reason"], "searches": n, "answer_chars": chars,
            "cited": cited, "retrieved": retrieved,
            "input_tokens": u["input_tokens"] + hit + wrote, "output_tokens": u["output_tokens"],
            "cost_usd": price(model, u["input_tokens"] + 1.25 * wrote, hit, u["output_tokens"], n)}


ASK = {"chatgpt": ask_chatgpt, "claude": ask_claude}


def host(url: str) -> str:
    return (urlsplit(url).hostname or "").lower().removeprefix("www.")


def clean(urls: list[str]) -> list[str]:
    """Drop query strings and fragments, then duplicates, keeping order."""
    return list(dict.fromkeys(urlsplit(u)._replace(query="", fragment="").geturl() for u in urls))


def site_pages(urls: list[str]) -> list[str]:
    return list(dict.fromkeys(urlsplit(u).path or "/" for u in urls if host(u) == SITE))


def observe(q: dict, engine: str, raw: dict) -> dict:
    # A cited URL was necessarily retrieved, even if the engine's source list omits it.
    cited = clean(raw.pop("cited"))
    retrieved = clean(raw.pop("retrieved") + cited)
    pages = {"cited": site_pages(cited), "retrieved": site_pages(retrieved)}
    return {"id": q["id"], "page": q["page"], "engine": engine, "status": "answered",
            "answered_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "searched": raw["searches"] > 0,
            "site_cited": bool(pages["cited"]), "site_retrieved": bool(pages["retrieved"]),
            "site_pages_cited": pages["cited"], "site_pages_retrieved": pages["retrieved"],
            "other_domains_cited": list(dict.fromkeys(h for h in map(host, cited) if h != SITE)),
            **raw, "cost_usd": round(raw["cost_usd"], 5), "cited_urls": cited, "retrieved_urls": retrieved}


def summarize(rows: list[dict], engines: list[str]) -> dict:
    def counts(rs: list[dict]) -> dict:
        ok = [r for r in rs if r["status"] == "answered"]
        return {"asked": len(rs), "answered": len(ok), "searched": sum(r["searched"] for r in ok),
                "site_cited": sum(r["site_cited"] for r in ok),
                "site_retrieved": sum(r["site_retrieved"] for r in ok)}

    def top(rs: list[dict]) -> list[list]:
        # Number of answers that cite the domain, not number of links.
        return [list(x) for x in
                Counter(h for r in rs for h in r.get("other_domains_cited", [])).most_common(15)]

    by_engine = {e: [r for r in rows if r["engine"] == e] for e in engines}
    return {
        "per_engine": {e: {**counts(rs), "cost_usd": round(sum(r.get("cost_usd", 0) for r in rs), 4),
                           "top_other_domains": top(rs)} for e, rs in by_engine.items()},
        "per_page": {p: {e: counts([r for r in rs if r["page"] == p]) for e, rs in by_engine.items()}
                     for p in dict.fromkeys(r["page"] for r in rows)},
        "top_other_domains": top(rows),
        "cost_usd": round(sum(r.get("cost_usd", 0) for r in rows), 4),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output", type=Path, help="JSON file to write")
    ap.add_argument("--engines", nargs="+", choices=list(ENGINES), default=list(ENGINES))
    ap.add_argument("--budget", type=float, default=2.75, help="stop before this many USD (default 2.75)")
    ap.add_argument("--limit", type=int, help="ask only the first N questions")
    ap.add_argument("--env-dir", type=Path, default=ROOT.parent)
    ap.add_argument("--resume", action="store_true",
                    help="keep the answered rows already in the output file; their cost counts toward --budget")
    args = ap.parse_args()

    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))[:args.limit]
    not_tested = dict(NOT_TESTED)
    keys = {}
    for e in args.engines:
        keys[e] = load_key(ENGINES[e]["key"], args.env_dir / ENGINES[e]["file"])
        if not keys[e]:
            not_tested[e] = f"{ENGINES[e]['key']} not found"
    engines = [e for e in args.engines if keys[e]]

    done = {}
    if args.resume and args.output.is_file():
        old = json.loads(args.output.read_text(encoding="utf-8"))["results"]
        done = {(r["id"], r["engine"]): r for r in old if r["status"] == "answered"}
    rows, spent, down = [], sum(r["cost_usd"] for r in done.values()), {}
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")

    def save() -> None:
        seen = {(r["id"], r["engine"]) for r in rows}
        kept = rows + [r for k, r in done.items() if k not in seen]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps({
            "started_utc": started, "site": SITE,
            "method": "vendor APIs with web search enabled; not identical to the consumer apps",
            "models": {e: ENGINES[e]["model"] for e in engines}, "max_searches": MAX_SEARCHES,
            "not_tested": not_tested, "summary": summarize(kept, engines), "results": kept,
        }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    for q in questions:
        for e in engines:
            if (q["id"], e) in done:
                row = done[q["id"], e]
            elif e in down:
                row = {"id": q["id"], "page": q["page"], "engine": e, "status": f"not asked: {down[e]}"}
            elif spent + RESERVE > args.budget:
                row = {"id": q["id"], "page": q["page"], "engine": e, "status": "skipped: budget"}
            else:
                try:
                    row = observe(q, e, ASK[e](q["question"], ENGINES[e]["model"], keys[e]))
                    spent += row["cost_usd"]
                except EngineError as err:
                    if isinstance(err, EngineDown):
                        down[e] = str(err)
                    row = {"id": q["id"], "page": q["page"], "engine": e, "status": f"error: {err}"}
            rows.append(row)
            save()  # after every answer, so an interrupted run keeps what it paid for
            print(f"{q['id']:<32} {e:<8} {row['status']:<16} searches={row.get('searches', '-')} "
                  f"cited={row.get('site_cited', '-')} retrieved={row.get('site_retrieved', '-')} "
                  f"stop={row.get('stop', '-')} total=${spent:.3f}", flush=True)
    save()
    print(json.dumps(summarize(rows, engines), indent=1))
    return 0 if rows and all(r["status"] == "answered" for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
