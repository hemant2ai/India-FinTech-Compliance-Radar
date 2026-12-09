#!/usr/bin/env python3
"""Sync official RBI & SEBI RSS feeds into searchable JSON, CSV, and RSS."""

from __future__ import annotations

import csv
import email.utils
import html
import json
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
JSON_OUT = DATA_DIR / "circulars.json"
CSV_OUT = ROOT / "compliance_circulars.csv"
RSS_OUT = ROOT / "feed.xml"
README_PATH = ROOT / "README.md"

FEEDS: list[dict[str, str]] = [
    {
        "regulator": "RBI",
        "source_type": "RBI Notifications",
        "url": "https://www.rbi.org.in/notifications_rss.xml",
    },
    {
        "regulator": "RBI",
        "source_type": "RBI Press Releases",
        "url": "https://www.rbi.org.in/pressreleases_rss.xml",
    },
    {
        "regulator": "SEBI",
        "source_type": "SEBI Updates",
        "url": "https://www.sebi.gov.in/sebirss.xml",
    },
]

CATEGORY_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("UPI & Payments", ("upi", "payment", "ppi", "prepaid", "npci", "pa-pg", "aggregator", "card", "tokenisation", "bbps")),
    ("Compliance & KYC", ("kyc", "aml", "pmla", "ckyc", "v-cip", "fraud", "cyber", "data", "audit", "ombudsman")),
    ("FEMA & Forex", ("fema", "forex", "lrs", "ecb", "overseas", "remittance", "export", "import")),
    ("Banking & NBFC", ("nbfc", "lending", "digital lending", "fldg", "priority sector", "crr", "slr", "repo", "bank", "co-lending")),
    ("Capital Markets / SEBI", ("sebi", "aif", "mutual fund", "reit", "invit", "ipo", "lodr", "insider", "broker", "depository", "demat")),
]


def clean_text(raw: str | None) -> str:
    """Strip HTML tags and normalize whitespace."""
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    stripped = re.sub(r"<[^>]+>", " ", unescaped)
    return re.sub(r"\s+", " ", stripped).strip()


def classify_circular(title: str, summary: str, regulator: str) -> str:
    """Assign a single clear FinTech compliance category."""
    haystack = f"{title} {summary}".lower()
    for category, keywords in CATEGORY_RULES:
        for kw in keywords:
            if re.search(rf"\b{re.escape(kw)}\b", haystack):
                return category
    if regulator == "SEBI":
        return "Capital Markets / SEBI"
    return "General Regulatory"


def parse_pub_date(raw_date: str | None) -> str:
    """Parse RFC-2822 or ISO date into ISO-8601 UTC date string (YYYY-MM-DD), or 'unknown'."""
    if not raw_date:
        return "unknown"
    text = raw_date.strip()
    try:
        dt = email.utils.parsedate_to_datetime(text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        pass
    m = re.match(r"(\d{4}-\d{2}-\d{2})", text)
    if m:
        return m.group(1)
    return "unknown"


def parse_rss_xml(xml_bytes: bytes, regulator: str, source_type: str) -> list[dict[str, Any]]:
    """Parse an RSS 2.0 XML payload into normalized circular dicts."""
    root = ET.fromstring(xml_bytes)
    items: list[dict[str, Any]] = []
    for item in root.findall(".//item"):
        title = clean_text(item.findtext("title"))
        link = (item.findtext("link") or "").strip()
        if not title or not link:
            continue
        summary = clean_text(item.findtext("description"))
        pub_raw = (item.findtext("pubDate") or "").strip()
        pub_date = parse_pub_date(pub_raw)
        category = classify_circular(title, summary, regulator)
        items.append(
            {
                "regulator": regulator,
                "source_type": source_type,
                "category": category,
                "title": title,
                "summary": summary[:400],
                "published_date": pub_date,
                "raw_pub_date": pub_raw,
                "link": link,
            }
        )
    return items


def fetch_feed(url: str, timeout: int = 15) -> bytes:
    """Download an official RSS XML feed."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "India-FinTech-Compliance-Radar/1.0 (+https://github.com/hemant2ai)"
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def deduplicate_and_sort(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate by canonical link and sort newest-first (unknown dates last)."""
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for rec in records:
        key = rec["link"].rstrip("/")
        if key in seen:
            continue
        seen.add(key)
        unique.append(rec)

    unique.sort(
        key=lambda r: (
            r["published_date"] != "unknown",
            r["published_date"] if r["published_date"] != "unknown" else "",
            r["regulator"],
            r["title"],
        ),
        reverse=True,
    )
    return unique


def write_rss(records: list[dict[str, Any]], generated_at: str) -> None:
    """Write a unified RSS 2.0 feed for downstream Slack/Telegram/RSS readers."""
    items_xml: list[str] = []
    for r in records[:50]:
        title = escape(f"[{r['regulator']} · {r['category']}] {r['title']}")
        link = escape(r["link"])
        desc = escape(r["summary"] or r["title"])
        pub = escape(r["raw_pub_date"] or r["published_date"])
        items_xml.append(
            "    <item>\n"
            f"      <title>{title}</title>\n"
            f"      <link>{link}</link>\n"
            f"      <guid isPermaLink=\"true\">{link}</guid>\n"
            f"      <description>{desc}</description>\n"
            f"      <pubDate>{pub}</pubDate>\n"
            "    </item>"
        )

    rss_doc = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "  <channel>\n"
        "    <title>India FinTech Compliance Radar (RBI + SEBI)</title>\n"
        "    <link>https://www.rbi.org.in/</link>\n"
        "    <description>Unified RBI and SEBI regulatory circulars and press releases.</description>\n"
        f"    <lastBuildDate>{escape(generated_at)}</lastBuildDate>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )
    RSS_OUT.write_text(rss_doc, encoding="utf-8")


def update_readme(records: list[dict[str, Any]], generated_at: str, feed_errors: list[str]) -> None:
    """Update the live circulars table in README.md."""
    if not README_PATH.exists():
        return
    text = README_PATH.read_text(encoding="utf-8")
    start_marker = "<!-- CIRCULARS:START -->"
    end_marker = "<!-- CIRCULARS:END -->"
    if start_marker not in text or end_marker not in text:
        return

    status_note = f"Feed warnings: {len(feed_errors)}" if feed_errors else "All official feeds healthy"
    lines = [
        f"_Last synced: `{generated_at}` | Total circulars: **{len(records)}** | {status_note}_",
        "",
        "| Date | Regulator | Category | Title |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for r in records[:15]:
        safe_title = r["title"].replace("|", "\\|")
        lines.append(
            f"| `{r['published_date']}` | {r['regulator']} | {r['category']} | [{safe_title}]({r['link']}) |"
        )

    block = f"{start_marker}\n" + "\n".join(lines) + f"\n{end_marker}"
    before = text.split(start_marker, 1)[0]
    after = text.split(end_marker, 1)[1]
    README_PATH.write_text(before + block + after, encoding="utf-8")


def write_outputs(records: list[dict[str, Any]], generated_at: str, feed_errors: list[str]) -> None:
    """Write JSON, CSV, RSS feed, and README snapshot."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": generated_at,
        "count": len(records),
        "feed_errors": feed_errors,
        "circulars": records,
    }
    JSON_OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    fieldnames = [
        "published_date",
        "regulator",
        "source_type",
        "category",
        "title",
        "summary",
        "link",
    ]
    with CSV_OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in records:
            writer.writerow({k: r[k] for k in fieldnames})

    write_rss(records, generated_at)
    update_readme(records, generated_at, feed_errors)


def main() -> int:
    collected: list[dict[str, Any]] = []
    feed_errors: list[str] = []
    for feed in FEEDS:
        try:
            raw_xml = fetch_feed(feed["url"])
            parsed = parse_rss_xml(raw_xml, feed["regulator"], feed["source_type"])
            collected.extend(parsed)
        except (urllib.error.URLError, TimeoutError, ET.ParseError) as exc:
            feed_errors.append(f"{feed['source_type']}: {exc}")

    records = deduplicate_and_sort(collected)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_outputs(records, generated_at, feed_errors)
    print(f"Synced {len(records)} RBI/SEBI circulars (feed errors: {len(feed_errors)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
