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
_Last synced: `2026-12-16T08:13:19Z` | Archived items: **204** (176 actionable, 28 routine/statistical) | Fresh feeds: **5/5**_

| Date | Regulator | Category | Impact | Title |
| :--- | :--- | :--- | :--- | :--- |
| `2026-12-16` | RBI | Uncategorized | Low | [Result of the 14-day Variable Rate Repo (VRR) auction held on December 16, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64203) |
| `2026-12-15` | RBI | Uncategorized | High | [Reserve Bank of India (Urban Co-operative Banks - Branch Authorisation) Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13792&Mode=0) |
| `2026-12-15` | RBI | Uncategorized | High | [Reserve Bank of India (Small Finance Banks - Branch Authorisation) Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13788&Mode=0) |
| `2026-12-15` | RBI | Compliance & KYC | High | [Reserve Bank of India (Rural Co-operative Banks - Branch Authorisation) Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13793&Mode=0) |
| `2026-12-15` | RBI | Pension & NPS | High | [Reserve Bank of India (Regional Rural Banks - Branch Authorisation) Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13791&Mode=0) |
| `2026-12-15` | RBI | Pension & NPS | High | [Reserve Bank of India (Payments Banks - Branch Authorisation) Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13789&Mode=0) |
| `2026-12-15` | RBI | Uncategorized | High | [Reserve Bank of India (Local Area Banks - Branch Authorisation) Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13790&Mode=0) |
| `2026-12-15` | RBI | Uncategorized | High | [Reserve Bank of India (Commercial Banks - Branch Authorisation) Amendment Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13787&Mode=0) |
| `2026-12-15` | RBI | Uncategorized | High | [RBI to conduct 14-day Variable Rate Repo (VRR) auction under LAF on December 16, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64200) |
| `2026-12-15` | RBI | Uncategorized | High | [RBI Issues Amendment Directions on ‘Branch Authorisation’](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64201) |
| `2026-12-15` | RBI | Uncategorized | Medium | [Swap Facility for FCNR (B) Deposits](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13786&Mode=0) |
| `2026-12-15` | RBI | Uncategorized | Low | [State Government Securities - Full Auction Result](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64198) |
| `2026-12-15` | RBI | Uncategorized | Low | [Result of Yield/Price Based Auction of State Government Securities](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64197) |
| `2026-12-14` | RBI | Uncategorized | Low | [Result of the 14-day Variable Rate Repo (VRR) auction held on December 14, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64191) |
| `2026-12-11` | RBI | Banking & NBFC | High | [Reserve Bank of India imposes monetary penalty on SRG Housing Finance Limited](http://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64183) |
<!-- CIRCULARS:END -->

## Local Usage

```bash
python sync_circulars.py
python -m unittest discover -s tests -v
```
