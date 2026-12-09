#!/usr/bin/env python3
"""Sync official Indian financial regulator feeds (RBI, SEBI, PFRDA, IFSCA)
into an enriched compliance dataset (JSON, CSV, RSS, and README snapshot).
"""

from __future__ import annotations

import csv
import email.utils
import html
import json
import re
import urllib.error
import urllib.parse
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

RSS_FEEDS: list[dict[str, str]] = [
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

PFRDA_HOME_URL = "https://www.pfrda.org.in/"
IFSCA_HOME_URL = "https://ifsca.gov.in/"

CATEGORY_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("UPI & Payments", ("upi", "payment", "ppi", "prepaid", "npci", "pa-pg", "aggregator", "card", "tokenisation", "bbps", "neft", "rtgs")),
    ("Compliance & KYC", ("kyc", "aml", "pmla", "ckyc", "v-cip", "fraud", "cyber", "cert-in", "vulnerability", "data", "audit", "ombudsman", "grievance")),
    ("FEMA & Forex", ("fema", "forex", "lrs", "ecb", "overseas", "remittance", "export", "import", "ifsc", "ifsca", "gift city")),
    ("Banking & NBFC", ("nbfc", "lending", "digital lending", "fldg", "priority sector", "crr", "slr", "repo", "bank", "co-lending", "basel", "npa")),
    ("Pension & NPS", ("nps", "pension", "pfrda", "apy", "atal pension", "pop", "cra", "annuity", "ups")),
    ("Capital Markets / SEBI", ("sebi", "aif", "mutual fund", "reit", "invit", "ipo", "lodr", "insider", "broker", "depository", "demat", "clearing", "stock exchange")),
]

ENTITY_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("Payment Aggregators / PPI", ("payment aggregator", "pa-pg", "ppi", "prepaid payment", "upi", "npci", "card", "bbps", "payment system")),
    ("NBFCs & Digital Lenders", ("nbfc", "digital lending", "lending service provider", "lsp", "fldg", "co-lending", "microfinance", "housing finance")),
    ("Banks (SCBs / SFBs)", ("scheduled commercial bank", "commercial bank", "small finance bank", "urban co-operative", "ucb", "rbi", "crr", "slr", "branch")),
    ("Capital Markets (Brokers / AIF / MF)", ("sebi", "stock exchange", "clearing", "depository", "mutual fund", "aif", "reit", "invit", "broker", "ria", "lodr", "demat")),
    ("Pension & NPS (PoPs / CRAs)", ("nps", "pfrda", "pension", "apy", "pop", "pops", "cra", "annuity", "ups")),
    ("GIFT City / IFSCA Entities", ("ifsca", "ifsc", "gift", "bullion", "global in house", "gic")),
]

OWNER_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("InfoSec & Engineering", ("cyber", "cert-in", "vulnerability", "vapt", "soc", "api", "digital", "upi", "tokenisation", "authentication", "2fa", "system", "it framework")),
    ("Risk & Credit", ("npa", "fldg", "provisioning", "capital adequacy", "basel", "credit", "underwriting", "exposure", "liquidity", "crr", "slr")),
    ("Operations & KYC", ("kyc", "aml", "pmla", "ckyc", "v-cip", "grievance", "ombudsman", "customer", "onboarding", "pop", "nps")),
    ("Finance & Treasury", ("forex", "fema", "lrs", "ecb", "remittance", "repo", "interest rate", "government securities", "g-sec", "auction", "t-bill")),
]

ACTION_TYPE_RULES: list[tuple[str, str, tuple[str, ...]]] = [
    ("Mandatory / Direction", "High", ("master direction", "master circular", "direction", "mandate", "adherence", "guidelines", "framework", "circular", "operationalisation")),
    ("Amendment", "High", ("amendment", "amended", "modification", "revised", "revision")),
    ("Enforcement / Penalty", "Medium", ("penalty", "adjudication", "imposes", "monetary penalty", "show cause", "prohibition", "cancel")),
    ("Consultation / Draft", "Medium", ("draft", "consultation", "discussion paper", "public comments", "inviting comments")),
]

DEADLINE_PATTERN = re.compile(
    r"(?:w\.e\.f\.?|effective(?:\s+from)?|on or before|latest by|within\s+\d+\s+(?:days?|months?|hours?)|by\s+\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}|\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{4})",
    re.I,
)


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
    if regulator == "PFRDA":
        return "Pension & NPS"
    if regulator == "IFSCA":
        return "FEMA & Forex"
    return "General Regulatory"


def detect_entities(title: str, summary: str, regulator: str) -> list[str]:
    """Infer applicable regulated entity types from circular text."""
    haystack = f"{title} {summary}".lower()
    matched: list[str] = []
    for label, keywords in ENTITY_RULES:
        if any(re.search(rf"\b{re.escape(kw)}\b", haystack) for kw in keywords):
            matched.append(label)
    if not matched:
        default_map = {
            "SEBI": ["Capital Markets (Brokers / AIF / MF)"],
            "PFRDA": ["Pension & NPS (PoPs / CRAs)"],
            "IFSCA": ["GIFT City / IFSCA Entities"],
        }
        matched = default_map.get(regulator, ["All Regulated Entities"])
    return matched


def detect_action_and_impact(title: str, summary: str, source_type: str) -> tuple[str, str]:
    """Classify action type and baseline compliance impact level."""
    haystack = f"{title} {summary} {source_type}".lower()
    for action_type, impact, keywords in ACTION_TYPE_RULES:
        if any(kw in haystack for kw in keywords):
            return action_type, impact
    return "Press Release / Update", "Low"


def detect_owner(title: str, summary: str) -> str:
    """Suggest internal team owner for compliance triage."""
    haystack = f"{title} {summary}".lower()
    for owner, keywords in OWNER_RULES:
        if any(re.search(rf"\b{re.escape(kw)}\b", haystack) for kw in keywords):
            return owner
    return "Legal & Compliance"


def extract_deadline_cue(title: str, summary: str) -> str:
    """Extract an explicit effective-date or deadline cue if stated; never fabricate."""
    m = DEADLINE_PATTERN.search(f"{title} {summary}")
    if m:
        return m.group(0).strip()
    return "Check circular text"


def parse_pub_date(raw_date: str | None) -> str:
    """Parse RFC-2822, DD-MM-YYYY, or ISO date into YYYY-MM-DD, or 'unknown'."""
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
    m_iso = re.match(r"(\d{4}-\d{2}-\d{2})", text)
    if m_iso:
        return m_iso.group(1)
    m_dmy = re.search(r"\b(\d{2})[-/.](\d{2})[-/.](\d{4})\b", text)
    if m_dmy:
        d, m, y = m_dmy.groups()
        return f"{y}-{m}-{d}"
    return "unknown"


def enrich_record(
    regulator: str,
    source_type: str,
    title: str,
    summary: str,
    published_date: str,
    raw_pub_date: str,
    link: str,
) -> dict[str, Any]:
    """Attach professional compliance triage metadata to a circular record."""
    category = classify_circular(title, summary, regulator)
    entities = detect_entities(title, summary, regulator)
    action_type, impact_level = detect_action_and_impact(title, summary, source_type)
    action_owner = detect_owner(title, summary)
    deadline_cue = extract_deadline_cue(title, summary)
    return {
        "regulator": regulator,
        "source_type": source_type,
        "category": category,
        "action_type": action_type,
        "impact_level": impact_level,
        "applicable_entities": entities,
        "action_owner": action_owner,
        "deadline_cue": deadline_cue,
        "title": title,
        "summary": summary[:400],
        "published_date": published_date,
        "raw_pub_date": raw_pub_date,
        "link": link,
    }


def parse_rss_xml(xml_bytes: bytes, regulator: str, source_type: str) -> list[dict[str, Any]]:
    """Parse an RSS 2.0 XML payload into enriched circular dicts."""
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
        items.append(enrich_record(regulator, source_type, title, summary, pub_date, pub_raw, link))
    return items


def parse_pfrda_html(html_text: str) -> list[dict[str, Any]]:
    """Parse PFRDA homepage circulars, amendments, and press releases."""
    items: list[dict[str, Any]] = []
    skip_phrases = ("tender", "gem bid", "recruitment", "result of phase", "awareness session", "awareness program", "hindi")
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html_text, re.S | re.I):
        href = m.group(1).strip()
        if "/w/" not in href:
            continue
        raw_text = clean_text(m.group(2))
        if len(raw_text) < 20 or any(p in raw_text.lower() for p in skip_phrases):
            continue
        date_match = re.search(r"\b(\d{2}-\d{2}-\d{4})\b", raw_text)
        pub_raw = date_match.group(1) if date_match else ""
        pub_date = parse_pub_date(pub_raw)
        clean_title = re.sub(r"\s*\b\d{2}-\d{2}-\d{4}\b\s*$", "", raw_text).strip()
        full_link = urllib.parse.urljoin(PFRDA_HOME_URL, href)
        source_type = "PFRDA Press Releases" if "press release" in clean_title.lower() else "PFRDA Circulars"
        items.append(enrich_record("PFRDA", source_type, clean_title, "", pub_date, pub_raw, full_link))
    return items


def parse_ifsca_html(html_text: str) -> list[dict[str, Any]]:
    """Parse IFSCA homepage legal directives and press releases."""
    items: list[dict[str, Any]] = []
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html_text, re.S | re.I):
        href = html.unescape(m.group(1).strip()).replace(" ", "%20")
        lower_href = href.lower()
        if "legal/index" not in lower_href and "pressrelease/index" not in lower_href:
            continue
        title = clean_text(m.group(2))
        if len(title) < 15:
            continue
        full_link = urllib.parse.urljoin(IFSCA_HOME_URL, href)
        source_type = "IFSCA Press Releases" if "pressrelease" in lower_href else "IFSCA Circulars & Legal"
        items.append(enrich_record("IFSCA", source_type, title, "", "unknown", "", full_link))
    return items


def fetch_url(url: str, timeout: int = 18) -> bytes:
    """Download an official feed or portal page."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) India-FinTech-Compliance-Radar/2.0"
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
            r["impact_level"] == "High",
            r["regulator"],
            r["title"],
        ),
        reverse=True,
    )
    return unique


def write_rss(records: list[dict[str, Any]], generated_at: str) -> None:
    """Write a unified RSS 2.0 feed for downstream Slack/Teams/RSS readers."""
    items_xml: list[str] = []
    for r in records[:60]:
        title = escape(f"[{r['regulator']} · {r['impact_level']} · {r['category']}] {r['title']}")
        link = escape(r["link"])
        desc = escape(
            f"Action: {r['action_type']} | Entities: {', '.join(r['applicable_entities'])} | Owner: {r['action_owner']}. {r['summary']}"
        )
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
        "    <title>India FinTech Compliance Radar (RBI, SEBI, PFRDA, IFSCA)</title>\n"
        "    <link>https://www.rbi.org.in/</link>\n"
        "    <description>Unified Indian financial regulatory circulars with entity applicability and action triage.</description>\n"
        f"    <lastBuildDate>{escape(generated_at)}</lastBuildDate>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )
    RSS_OUT.write_text(rss_doc, encoding="utf-8")


def update_readme(records: list[dict[str, Any]], generated_at: str, feed_health: list[dict[str, Any]]) -> None:
    """Update the live circulars table in README.md."""
    if not README_PATH.exists():
        return
    text = README_PATH.read_text(encoding="utf-8")
    start_marker = "<!-- CIRCULARS:START -->"
    end_marker = "<!-- CIRCULARS:END -->"
    if start_marker not in text or end_marker not in text:
        return

    ok_count = sum(1 for f in feed_health if f["status"] == "ok")
    lines = [
        f"_Last synced: `{generated_at}` | Total circulars: **{len(records)}** | Healthy feeds: **{ok_count}/{len(feed_health)}**_",
        "",
        "| Date | Regulator | Impact | Applicability | Title |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in records[:15]:
        safe_title = r["title"].replace("|", "\\|")
        entities = ", ".join(r["applicable_entities"][:2])
        lines.append(
            f"| `{r['published_date']}` | {r['regulator']} | {r['impact_level']} | {entities} | [{safe_title}]({r['link']}) |"
        )

    block = f"{start_marker}\n" + "\n".join(lines) + f"\n{end_marker}"
    before = text.split(start_marker, 1)[0]
    after = text.split(end_marker, 1)[1]
    README_PATH.write_text(before + block + after, encoding="utf-8")


def write_outputs(records: list[dict[str, Any]], generated_at: str, feed_health: list[dict[str, Any]]) -> None:
    """Write JSON, CSV, RSS feed, and README snapshot."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": generated_at,
        "count": len(records),
        "feed_health": feed_health,
        "circulars": records,
    }
    JSON_OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    fieldnames = [
        "published_date",
        "regulator",
        "source_type",
        "impact_level",
        "action_type",
        "category",
        "applicable_entities",
        "action_owner",
        "deadline_cue",
        "title",
        "summary",
        "link",
    ]
    with CSV_OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in records:
            row = {k: r[k] for k in fieldnames}
            row["applicable_entities"] = "; ".join(r["applicable_entities"])
            writer.writerow(row)

    write_rss(records, generated_at)
    update_readme(records, generated_at, feed_health)


def main() -> int:
    collected: list[dict[str, Any]] = []
    feed_health: list[dict[str, Any]] = []

    for feed in RSS_FEEDS:
        try:
            raw_xml = fetch_url(feed["url"])
            parsed = parse_rss_xml(raw_xml, feed["regulator"], feed["source_type"])
            collected.extend(parsed)
            feed_health.append({"source": feed["source_type"], "regulator": feed["regulator"], "status": "ok", "count": len(parsed)})
        except (urllib.error.URLError, TimeoutError, ET.ParseError) as exc:
            feed_health.append({"source": feed["source_type"], "regulator": feed["regulator"], "status": "error", "error": str(exc)})

    for name, regulator, url, parser in [
        ("PFRDA Portal", "PFRDA", PFRDA_HOME_URL, parse_pfrda_html),
        ("IFSCA Portal", "IFSCA", IFSCA_HOME_URL, parse_ifsca_html),
    ]:
        try:
            html_text = fetch_url(url).decode("utf-8", "ignore")
            parsed = parser(html_text)
            collected.extend(parsed)
            feed_health.append({"source": name, "regulator": regulator, "status": "ok", "count": len(parsed)})
        except (urllib.error.URLError, TimeoutError, UnicodeDecodeError) as exc:
            feed_health.append({"source": name, "regulator": regulator, "status": "error", "error": str(exc)})

    records = deduplicate_and_sort(collected)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_outputs(records, generated_at, feed_health)
    ok_feeds = sum(1 for f in feed_health if f["status"] == "ok")
    print(f"Synced {len(records)} circulars across {ok_feeds}/{len(feed_health)} regulator feeds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
