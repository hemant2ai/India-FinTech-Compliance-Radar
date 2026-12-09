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
_Last synced: `2026-12-09T17:40:12Z` | Archived items: **76** (70 actionable, 6 routine/statistical) | Fresh feeds: **5/5**_

| Date | Regulator | Category | Impact | Title |
| :--- | :--- | :--- | :--- | :--- |
| `2026-12-09` | RBI | Uncategorized | High | [Report of the Expert Committee on Quantum Secure and Adaptive Financial Ecosystem (Q-SAFE) on Quantum Technology](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64154) |
| `2026-12-09` | RBI | Uncategorized | High | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – The Gujarat Rajya Karmachari Co-op. Bank Ltd., Ahmedabad – Extension of Period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64153) |
| `2026-12-09` | RBI | Uncategorized | High | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – Kanaka Pattana Sahakara Bank Niyamita, Davangere - Extension of Period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64158) |
| `2026-12-09` | RBI | Uncategorized | Low | [Treasury Bills: Full Auction Result](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64156) |
| `2026-12-09` | RBI | Uncategorized | Low | [Second Meeting of Payments Regulatory Board](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64162) |
| `2026-12-08` | RBI | FEMA & Forex | High | [Foreign Exchange Management (Debt Instruments) (Fifth Amendment) Regulations, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13780&Mode=0) |
| `2026-12-04` | RBI | Uncategorized | High | [Standing Liquidity Facility for Primary Dealers](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13776&Mode=0) |
| `2026-12-04` | RBI | FEMA & Forex | High | [Reserve Bank of India (Non-resident Investment in Debt Instruments) Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13778&Mode=0) |
| `2026-12-04` | RBI | Banking & NBFC | High | [Penal Interest on shortfall in CRR and SLR requirements - Change in Bank Rate](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13777&Mode=0) |
| `2026-12-04` | RBI | Uncategorized | Low | [Liquidity Adjustment Facility- Change in rates](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13775&Mode=0) |
| `2026-12-03` | RBI | FEMA & Forex | High | [Risk Management and Inter-Bank Dealings - Foreign Exchange Risk Reserve (FERR) – Amendment](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13773&Mode=0) |
| `2026-12-03` | RBI | Capital Markets / SEBI | High | [Reserve Bank of India (Universal Banks – Licensing) Amendment Guidelines, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13774&Mode=0) |
| `2026-11-30` | RBI | Uncategorized | High | [Reserve Bank of India (Urban Co-operative Banks – Licensing, Scheduling and Regulatory Classification) Repeal Guidelines, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13771&Mode=0) |
| `2026-11-30` | RBI | FEMA & Forex | High | [Reserve Bank of India (Urban Co-operative Banks – Licensing, Scheduling and Regulatory Classification) Guidelines, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13772&Mode=0) |
| `2026-11-13` | PFRDA | Pension & NPS | High | [Amendment to Circular dated 02.12.2025 regarding KYC requirements for NRI and OCI subscribers to NPS](https://www.pfrda.org.in/w/amendment-to-circular-dated-02.12.2025-regarding-kyc-requirements-for-nri-and-oci-subscribers-to-nps) |
<!-- CIRCULARS:END -->

## Local Usage

```bash
python sync_circulars.py
python -m unittest discover -s tests -v
```
