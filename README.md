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
_Last synced: `2026-12-11T22:35:20Z` | Archived items: **143** (129 actionable, 14 routine/statistical) | Fresh feeds: **3/5**_

| Date | Regulator | Category | Impact | Title |
| :--- | :--- | :--- | :--- | :--- |
| `2026-12-11` | RBI | Uncategorized | Low | [Result of Underwriting Auction conducted on December 11, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64176) |
| `2026-12-10` | RBI | Banking & NBFC | High | [Reserve Bank of India (Rural Co-operative Banks – Credit Facilities) – Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13784&Mode=0) |
| `2026-12-10` | RBI | Uncategorized | High | [Reserve Bank of India (Rural Co-operative Banks – Concentration Risk Management) Repeal Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13785&Mode=0) |
| `2026-12-10` | RBI | Banking & NBFC | High | [Reserve Bank of India (Rural Co-operative Banks - Concentration Risk Management) Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13783&Mode=0) |
| `2026-12-10` | RBI | Banking & NBFC | High | [Reserve Bank invites public comments on the draft “Reserve Bank of India (Non-Banking Financial Companies – Acquisition of Shareholding or Control) Amendment Directions, 2026”](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64171) |
| `2026-12-10` | RBI | Uncategorized | High | [Re-organisation of districts in the NCT of Delhi - Lead Bank responsibility - North East district](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13781&Mode=0) |
| `2026-12-10` | RBI | Uncategorized | High | [Guidance on Responsible Adoption of Artificial Intelligence (RAAI Guidance) in the Financial Sector, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64170) |
| `2026-12-10` | RBI | Uncategorized | High | [Final Directions on Concentration Norms of RCBs](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64173) |
| `2026-12-10` | RBI | Uncategorized | High | [Developments in India’s Balance of Payments for the Month of October 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64172) |
| `2026-12-10` | RBI | Uncategorized | Low | [Guidance on Responsible Adoption of Artificial Intelligence (RAAI Guidance) in the Financial Sector, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13782&Mode=0) |
| `2026-12-10` | RBI | FEMA & Forex | Medium | [Foreign Exchange Turnover Data: November 23, 2026 – November 27, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64168) |
| `2026-12-10` | RBI | FEMA & Forex | Medium | [Foreign Exchange Turnover Data: November 16, 2026 – November 20, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64167) |
| `2026-12-10` | RBI | FEMA & Forex | Medium | [Foreign Exchange Turnover Data: November 09, 2026 – November 13, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64166) |
| `2026-12-10` | RBI | FEMA & Forex | Medium | [Foreign Exchange Turnover Data: November 02, 2026 – November 06, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64165) |
| `2026-12-10` | RBI | Uncategorized | Low | [Alteration in the name of “JSC VTB Bank” to “VTB Bank (Public Joint-Stock Company)” in the Second Schedule to the Reserve Bank of India Act, 1934](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64169) |
<!-- CIRCULARS:END -->

## Local Usage

```bash
python sync_circulars.py
python -m unittest discover -s tests -v
```
