#!/usr/bin/env python3
"""Sync official Indian financial regulator feeds (RBI, SEBI, PFRDA, IFSCA)
into an append-only, enriched compliance archive (JSON, CSV, RSS, and README).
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

RSS_FEEDS: list[dict[str, Any]] = [
    {
        "regulator": "RBI",
        "source_type": "RBI Notifications",
        "url": "https://www.rbi.org.in/notifications_rss.xml",
        "max_stale_days": 14,
    },
    {
        "regulator": "RBI",
        "source_type": "RBI Press Releases",
        "url": "https://www.rbi.org.in/pressreleases_rss.xml",
        "max_stale_days": 7,
    },
    {
        "regulator": "SEBI",
        "source_type": "SEBI Updates",
        "url": "https://www.sebi.gov.in/sebirss.xml",
        "max_stale_days": 14,
    },
]

PFRDA_HOME_URL = "https://www.pfrda.org.in/"
IFSCA_HOME_URL = "https://ifsca.gov.in/"

# Ordered rules: check specific regimes (FEMA, Pension, Capital Markets) before Payments/KYC
# to avoid false positives like "FEMA (Debt Instruments)" -> UPI & Payments.
CATEGORY_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("FEMA & Forex", ("fema", "foreign exchange", "forex", "lrs", "ecb", "overseas investment", "debt instruments", "remittance", "ifsc", "ifsca", "gift city")),
    ("Pension & NPS", ("nps", "pension", "pfrda", "apy", "atal pension", "ups jeewan")),
    ("Capital Markets / SEBI", ("sebi", "aif", "mutual fund", "reit", "invit", "ipo", "lodr", "insider trading", "stock exchange", "clearing corporation", "depository", "demat")),
    ("UPI & Payments", ("upi", "payment aggregator", "pa-pg", "prepaid payment", "ppi", "npci", "card tokenisation", "bbps", "neft", "rtgs", "imps", "payment system")),
    ("Compliance & KYC", ("kyc", "aml", "pmla", "ckyc", "v-cip", "cyber security", "cert-in", "vapt", "fraud risk", "ombudsman", "grievance redressal")),
    ("Banking & NBFC", ("nbfc", "digital lending", "fldg", "co-lending", "priority sector", "crr", "slr", "basel", "npa", "housing finance", "lending service provider")),
]

ENTITY_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("Payment Aggregators / PPI", ("payment aggregator", "pa-pg", "ppi", "prepaid payment", "upi", "npci", "bbps", "payment system")),
    ("NBFCs & Digital Lenders", ("nbfc", "digital lending", "lending service provider", "lsp", "fldg", "co-lending", "microfinance", "housing finance")),
    ("Banks (SCBs / SFBs)", ("scheduled commercial bank", "commercial bank", "small finance bank", "urban co-operative", "ucb", "crr", "slr")),
    ("Capital Markets (Brokers / AIF / MF)", ("sebi", "stock exchange", "clearing corporation", "depository", "mutual fund", "aif", "reit", "invit", "broker", "ria", "lodr", "demat")),
    ("Pension & NPS (PoPs / CRAs)", ("nps", "pfrda", "pension", "apy", "pop", "pops", "cra", "annuity", "ups")),
    ("GIFT City / IFSCA Entities", ("ifsca", "ifsc", "gift", "bullion", "global in house", "gic")),
]

OWNER_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("InfoSec & Engineering", ("cyber", "cert-in", "vulnerability", "vapt", "soc", "api", "upi", "tokenisation", "authentication", "2fa", "it framework")),
    ("Risk & Credit", ("npa", "fldg", "provisioning", "capital adequacy", "basel", "credit", "underwriting", "exposure", "liquidity", "crr", "slr")),
    ("Operations & KYC", ("kyc", "aml", "pmla", "ckyc", "v-cip", "grievance", "ombudsman", "onboarding", "pop", "nps")),
    ("Finance & Treasury", ("forex", "fema", "lrs", "ecb", "remittance", "repo", "government securities", "g-sec", "auction", "t-bill")),
]

ACTION_TYPE_RULES: list[tuple[str, str, tuple[str, ...]]] = [
    ("Mandatory / Direction", "High", ("master direction", "master circular", "direction", "mandate", "adherence", "guidelines", "framework", "circular", "operationalisation")),
    ("Amendment", "High", ("amendment", "amended", "modification", "revised", "revision")),
    ("Enforcement / Penalty", "Medium", ("penalty", "adjudication", "imposes", "monetary penalty", "show cause", "prohibition", "cancel")),
    ("Consultation / Draft", "Medium", ("draft", "consultation", "discussion paper", "public comments", "inviting comments")),
]

NOISE_PATTERNS: tuple[str, ...] = (
    r"\bmoney supply\b",
    r"\breserve money\b",
    r"\bweekly statistical supplement\b",
    r"\btreasury bill\b",
    r"\bt-bill\b",
    r"\bsovereign gold bond\b",
    r"\bsgb\b",
    r"\bstate development loan\b",
    r"\bsdl auction\b",
    r"\bgovernment of india.*auction\b",
    r"\bways and means advances\b",
    r"\bscheduled banks.? statement\b",
    r"\bforex reserves\b",
    r"\bredemption price\b",
    r"\bpremature redemption\b",
    r"\bbank holiday\b",
    r"\bextension of direction\b.*\bco-operative bank\b",
    r"\bextension of period\b.*\bco-operative bank\b",
)

DEADLINE_PATTERN = re.compile(
    r"(?:(?:w\.e\.f\.?|effective(?:\s+from)?|on or before|latest by)\s+(?:\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}|\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{4})|within\s+\d+\s+(?:days?|months?|hours?)|\b(?:by\s+)?\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{4})",
    re.I,
)


def clean_text(raw: str | None) -> str:
    """Strip HTML tags and normalize whitespace."""
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    stripped = re.sub(r"<[^>]+>", " ", unescaped)
    return re.sub(r"\s+", " ", stripped).strip()


def is_noise_item(title: str, summary: str) -> bool:
    """Identify routine statistical releases, bond auctions, and non-fintech bank extensions."""
    haystack = f"{title} {summary}".lower()
    return any(re.search(pat, haystack) for pat in NOISE_PATTERNS)


def classify_circular(title: str, summary: str, regulator: str) -> str:
    """Assign a high-precision FinTech compliance category, or 'Uncategorized' when unsure."""
    if is_noise_item(title, summary):
        return "Routine / Statistical"
    haystack = f"{title} {summary}".lower()
    for category, keywords in CATEGORY_RULES:
        for kw in keywords:
            if re.search(rf"\b{re.escape(kw)}\b", haystack):
                return category
    if regulator == "PFRDA":
        return "Pension & NPS"
    if regulator == "IFSCA":
        return "FEMA & Forex"
    return "Uncategorized"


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


def detect_action_and_impact(title: str, summary: str, source_type: str, noise: bool) -> tuple[str, str]:
    """Classify action type and baseline compliance impact level."""
    if noise:
        return "Routine / Statistical", "Low"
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


def canonical_key(regulator: str, link: str) -> str:
    """Stable archive key (regulator + canonical link)."""
    return f"{regulator}::{link.strip().rstrip('/')}"


def enrich_record(
    regulator: str,
    source_type: str,
    title: str,
    summary: str,
    published_date: str,
    raw_pub_date: str,
    link: str,
    seen_at: str = "",
) -> dict[str, Any]:
    """Attach professional compliance triage metadata to a circular record."""
    noise = is_noise_item(title, summary)
    category = classify_circular(title, summary, regulator)
    entities = detect_entities(title, summary, regulator)
    action_type, impact_level = detect_action_and_impact(title, summary, source_type, noise)
    action_owner = detect_owner(title, summary)
    deadline_cue = extract_deadline_cue(title, summary)
    return {
        "id": canonical_key(regulator, link),
        "regulator": regulator,
        "source_type": source_type,
        "category": category,
        "is_noise": noise,
        "action_type": action_type,
        "impact_level": impact_level,
        "applicable_entities": entities,
        "action_owner": action_owner,
        "deadline_cue": deadline_cue,
        "title": title,
        "summary": summary[:400],
        "published_date": published_date,
        "raw_pub_date": raw_pub_date,
        "link": link.strip(),
        "first_seen": seen_at,
        "last_seen": seen_at,
    }


def parse_rss_xml(xml_bytes: bytes, regulator: str, source_type: str, seen_at: str = "") -> list[dict[str, Any]]:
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
        items.append(enrich_record(regulator, source_type, title, summary, pub_date, pub_raw, link, seen_at))
    return items


def parse_pfrda_html(html_text: str, seen_at: str = "") -> list[dict[str, Any]]:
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
        items.append(enrich_record("PFRDA", source_type, clean_title, "", pub_date, pub_raw, full_link, seen_at))
    return items


def parse_ifsca_html(html_text: str, seen_at: str = "") -> list[dict[str, Any]]:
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
        items.append(enrich_record("IFSCA", source_type, title, "", "unknown", "", full_link, seen_at))
    return items


def assess_feed_freshness(
    source: str,
    regulator: str,
    items: list[dict[str, Any]],
    now: datetime,
    max_stale_days: int = 14,
) -> dict[str, Any]:
    """Evaluate feed health by item count and latest publication freshness, not HTTP status alone."""
    if not items:
        return {"source": source, "regulator": regulator, "status": "stale", "count": 0, "latest_date": "unknown", "reason": "0 items returned"}
    dated = [r["published_date"] for r in items if r["published_date"] != "unknown"]
    if not dated:
        return {"source": source, "regulator": regulator, "status": "ok", "count": len(items), "latest_date": "unknown", "reason": "Undated portal listing"}
    latest_str = max(dated)
    latest_dt = datetime.strptime(latest_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    age_days = (now - latest_dt).days
    status = "stale" if age_days > max_stale_days else "ok"
    return {
        "source": source,
        "regulator": regulator,
        "status": status,
        "count": len(items),
        "latest_date": latest_str,
        "age_days": age_days,
    }


def merge_archive(existing: list[dict[str, Any]], incoming: list[dict[str, Any]], seen_at: str) -> list[dict[str, Any]]:
    """Append-only archive merge keyed by canonical (regulator, link), preserving first_seen."""
    by_id: dict[str, dict[str, Any]] = {}
    for old in existing:
        key = old.get("id") or canonical_key(old.get("regulator", ""), old.get("link", ""))
        if key:
            by_id[key] = old

    for rec in incoming:
        key = rec["id"]
        if key in by_id:
            prev_first = by_id[key].get("first_seen") or seen_at
            rec["first_seen"] = prev_first
        else:
            rec["first_seen"] = rec["first_seen"] or seen_at
        rec["last_seen"] = seen_at
        by_id[key] = rec

    merged = list(by_id.values())
    merged.sort(
        key=lambda r: (
            r["published_date"] != "unknown",
            r["published_date"] if r["published_date"] != "unknown" else "",
            not r.get("is_noise", False),
            r["impact_level"] == "High",
            r["regulator"],
            r["title"],
        ),
        reverse=True,
    )
    return merged


def fetch_url(url: str, timeout: int = 18) -> bytes:
    """Download an official feed or portal page."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) India-FinTech-Compliance-Radar/2.1"
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def write_rss(records: list[dict[str, Any]], generated_at: str) -> None:
    """Write a unified RSS 2.0 feed excluding routine statistical noise."""
    actionable = [r for r in records if not r.get("is_noise", False)][:60]
    items_xml: list[str] = []
    for r in actionable:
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
        "    <description>Actionable Indian financial regulatory circulars (routine statistical noise filtered).</description>\n"
        f"    <lastBuildDate>{escape(generated_at)}</lastBuildDate>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )
    RSS_OUT.write_text(rss_doc, encoding="utf-8")


def update_readme(records: list[dict[str, Any]], generated_at: str, feed_health: list[dict[str, Any]]) -> None:
    """Update the live actionable circulars table in README.md."""
    if not README_PATH.exists():
        return
    text = README_PATH.read_text(encoding="utf-8")
    start_marker = "<!-- CIRCULARS:START -->"
    end_marker = "<!-- CIRCULARS:END -->"
    if start_marker not in text or end_marker not in text:
        return

    ok_count = sum(1 for f in feed_health if f["status"] == "ok")
    actionable = [r for r in records if not r.get("is_noise", False)]
    lines = [
        f"_Last synced: `{generated_at}` | Archived items: **{len(records)}** ({len(actionable)} actionable, {len(records) - len(actionable)} routine/statistical) | Fresh feeds: **{ok_count}/{len(feed_health)}**_",
        "",
        "| Date | Regulator | Category | Impact | Title |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in actionable[:15]:
        safe_title = r["title"].replace("|", "\\|")
        lines.append(
            f"| `{r['published_date']}` | {r['regulator']} | {r['category']} | {r['impact_level']} | [{safe_title}]({r['link']}) |"
        )

    block = f"{start_marker}\n" + "\n".join(lines) + f"\n{end_marker}"
    before = text.split(start_marker, 1)[0]
    after = text.split(end_marker, 1)[1]
    README_PATH.write_text(before + block + after, encoding="utf-8")


def write_outputs(records: list[dict[str, Any]], generated_at: str, feed_health: list[dict[str, Any]]) -> None:
    """Write JSON archive, CSV, RSS feed, and README snapshot."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": generated_at,
        "count": len(records),
        "actionable_count": sum(1 for r in records if not r.get("is_noise", False)),
        "feed_health": feed_health,
        "circulars": records,
    }
    JSON_OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    fieldnames = [
        "published_date",
        "regulator",
        "source_type",
        "is_noise",
        "impact_level",
        "action_type",
        "category",
        "applicable_entities",
        "action_owner",
        "deadline_cue",
        "first_seen",
        "last_seen",
        "title",
        "summary",
        "link",
    ]
    with CSV_OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in records:
            row = {k: r.get(k, "") for k in fieldnames}
            row["applicable_entities"] = "; ".join(r.get("applicable_entities", []))
            writer.writerow(row)

    write_rss(records, generated_at)
    update_readme(records, generated_at, feed_health)


def load_existing_archive() -> list[dict[str, Any]]:
    """Load existing archived circulars if present."""
    if not JSON_OUT.exists():
        return []
    try:
        data = json.loads(JSON_OUT.read_text(encoding="utf-8"))
        return data.get("circulars", [])
    except (json.JSONDecodeError, OSError):
        return []


def main() -> int:
    now = datetime.now(timezone.utc)
    seen_at = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    incoming: list[dict[str, Any]] = []
    feed_health: list[dict[str, Any]] = []

    for feed in RSS_FEEDS:
        try:
            raw_xml = fetch_url(feed["url"])
            parsed = parse_rss_xml(raw_xml, feed["regulator"], feed["source_type"], seen_at)
            incoming.extend(parsed)
            feed_health.append(
                assess_feed_freshness(feed["source_type"], feed["regulator"], parsed, now, feed["max_stale_days"])
            )
        except (urllib.error.URLError, TimeoutError, ET.ParseError) as exc:
            feed_health.append({"source": feed["source_type"], "regulator": feed["regulator"], "status": "error", "error": str(exc)})

    for name, regulator, url, parser, max_stale in [
        ("PFRDA Portal", "PFRDA", PFRDA_HOME_URL, parse_pfrda_html, 45),
        ("IFSCA Portal", "IFSCA", IFSCA_HOME_URL, parse_ifsca_html, 45),
    ]:
        try:
            html_text = fetch_url(url).decode("utf-8", "ignore")
            parsed = parser(html_text, seen_at)
            incoming.extend(parsed)
            feed_health.append(assess_feed_freshness(name, regulator, parsed, now, max_stale))
        except (urllib.error.URLError, TimeoutError, UnicodeDecodeError) as exc:
            feed_health.append({"source": name, "regulator": regulator, "status": "error", "error": str(exc)})

    existing = load_existing_archive()
    records = merge_archive(existing, incoming, seen_at)
    write_outputs(records, seen_at, feed_health)
    ok_feeds = sum(1 for f in feed_health if f["status"] == "ok")
    actionable = sum(1 for r in records if not r.get("is_noise", False))
    print(f"Archived {len(records)} circulars ({actionable} actionable) across {ok_feeds}/{len(feed_health)} fresh feeds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
