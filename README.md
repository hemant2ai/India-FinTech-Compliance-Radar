# India-FinTech-Compliance-Radar

[![CI](https://github.com/hemant2ai/India-FinTech-Compliance-Radar/actions/workflows/ci.yml/badge.svg)](https://github.com/hemant2ai/India-FinTech-Compliance-Radar/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Why Use This Instead of Checking Regulator Portals or ChatGPT?

Checking RBI, SEBI, PFRDA, and IFSCA manually every morning means opening 5+ portals and wading through T-bill auctions, Sovereign Gold Bond prices, and routine statistical releases. ChatGPT cannot give you a live, auditable feed of today's circulars. This tool **filters out statistical noise by default**, tags each item by **licensed entity applicability** and **internal owner team**, keeps an **append-only archive**, and lets you export an **Audit CSV** with your team's review notes.

> **Disclaimer & Known Limits (Read Before Use)**
> - **Not Legal Advice**: This is an open-source regulatory monitoring tool, not legal or compliance advice. Always verify the full circular PDF and annexures on the official regulator portal before acting.
> - **Classifier Precision**: Verified at **100% (10/10)** on our labeled regression fixture set (covering FEMA, UPI/PPI, KYC/AML, NBFC, SEBI, PFRDA, IFSCA, statistical noise, and `Uncategorized` fallback). Real-world circular phrasing outside our rules falls back to `Uncategorized` rather than guessing.
> - **Known Source Gaps**: `IRDAI` (504 timeout) and `NPCI` (403 WAF block) are not auto-scraped in CI; direct official links are provided in the portal's Regulatory Desks bar.

## What Makes This Useful for Compliance Professionals

- **Noise Filtering by Default**: Routine T-bill auctions, Sovereign Gold Bond redemptions, money-supply statistics, and routine co-op bank extensions are tagged `Routine / Statistical` and hidden by default (toggleable in the UI).
- **Entity Applicability Matrix**: Filter by `Payment Aggregators / PPI`, `NBFCs & Digital Lenders`, `Banks (SCBs / SFBs)`, `Capital Markets (Brokers / AIF / MF)`, `Pension & NPS (PoPs / CRAs)`, or `GIFT City / IFSCA Entities`.
- **Freshness-Based Feed Health**: Tracks latest publication date and staleness window per regulator, not just HTTP `200`.
- **Append-Only Archive**: Preserves `first_seen` and `last_seen` timestamps across syncs keyed by `(regulator, canonical_link)`.
- **Audit-Ready Triage**: Save review status and internal notes in your browser and export an Audit CSV.

## Latest Actionable Circulars

<!-- CIRCULARS:START -->
_Last synced: `2026-12-12T12:46:23Z` | Archived items: **163** (146 actionable, 17 routine/statistical) | Fresh feeds: **5/5**_

| Date | Regulator | Category | Impact | Title |
| :--- | :--- | :--- | :--- | :--- |
| `2026-12-11` | RBI | Banking & NBFC | High | [Reserve Bank of India imposes monetary penalty on SRG Housing Finance Limited](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64183) |
| `2026-12-11` | RBI | Uncategorized | High | [Reserve Bank of India imposes monetary penalty on Globe Fincap Limited](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64184) |
| `2026-12-11` | RBI | Uncategorized | High | [Reserve Bank of India imposes monetary penalty on Consolidated Finvest and Holdings Limited](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64181) |
| `2026-12-11` | RBI | Uncategorized | High | [RBI to conduct 14-day Variable Rate Repo (VRR) auction under LAF on December 14, 2026](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64189) |
| `2026-12-11` | RBI | Uncategorized | High | [RBI issues Draft Amendment Directions on ‘Internal Grievance Redress Mechanism’](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64187) |
| `2026-12-11` | RBI | Capital Markets / SEBI | High | [RBI cancels Certificate of Registration of 36 NBFCs](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64186) |
| `2026-12-11` | RBI | Uncategorized | Low | [Result of Underwriting Auction conducted on December 11, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64176) |
| `2026-12-11` | RBI | Banking & NBFC | Low | [Auction of State Government Securities](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64188) |
| `2026-12-11` | RBI | Banking & NBFC | Medium | [27 NBFCs surrender their Certificate of Registration to the RBI](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64185) |
| `2026-12-10` | RBI | Banking & NBFC | High | [Reserve Bank of India (Rural Co-operative Banks – Credit Facilities) – Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13784&Mode=0) |
| `2026-12-10` | RBI | Banking & NBFC | High | [Reserve Bank of India (Rural Co-operative Banks – Credit Facilities) – Amendment Directions, 2026](http://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13784&Mode=0) |
| `2026-12-10` | RBI | Uncategorized | High | [Reserve Bank of India (Rural Co-operative Banks – Concentration Risk Management) Repeal Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13785&Mode=0) |
| `2026-12-10` | RBI | Uncategorized | High | [Reserve Bank of India (Rural Co-operative Banks – Concentration Risk Management) Repeal Directions, 2026](http://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13785&Mode=0) |
| `2026-12-10` | RBI | Banking & NBFC | High | [Reserve Bank of India (Rural Co-operative Banks - Concentration Risk Management) Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13783&Mode=0) |
| `2026-12-10` | RBI | Banking & NBFC | High | [Reserve Bank of India (Rural Co-operative Banks - Concentration Risk Management) Directions, 2026](http://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13783&Mode=0) |
<!-- CIRCULARS:END -->

## Local Usage

```bash
python sync_circulars.py
python -m unittest discover -s tests -v
```
