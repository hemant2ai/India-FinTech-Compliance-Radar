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
_Last synced: `2026-12-18T11:42:44Z` | Archived items: **248** (216 actionable, 32 routine/statistical) | Fresh feeds: **5/5**_

| Date | Regulator | Category | Impact | Title |
| :--- | :--- | :--- | :--- | :--- |
| `2026-12-18` | RBI | Compliance & KYC | High | [626 th Meeting of Central Board of the Reserve Bank of India](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64217) |
| `2026-12-18` | PFRDA | Pension & NPS | High | [Atal Pension Yojana (APY) Crosses Historic Milestone: Gross Enrolments Surpass 10 Crore](https://www.pfrda.org.in/w/atal-pension-yojana-apy-crosses-historic-milestone-gross-enrolments-surpass-10-crore) |
| `2026-12-18` | RBI | Uncategorized | Low | [Result of Underwriting Auction conducted on December 18, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64216) |
| `2026-12-18` | RBI | Uncategorized | Low | [Minutes of the Monetary Policy Committee Meeting, December 2 to 4, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64220) |
| `2026-12-18` | RBI | Uncategorized | Low | [Government Stock - Full Auction Results](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64219) |
| `2026-12-18` | RBI | Uncategorized | Low | [Government Stock - Auction Results: Cut-off](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64218) |
| `2026-12-17` | RBI | Uncategorized | High | [RBI to conduct 14-day Variable Rate Repo (VRR) auction under LAF on December 17, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64208) |
| `2026-12-17` | RBI | Uncategorized | High | [RBI imposes monetary penalty on Sai Sanjivani Co-operative Bank Ltd](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64213) |
| `2026-12-17` | RBI | Uncategorized | High | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – The Valsad Mahila Nagrik Sahakari Bank Ltd., Valsad Gujarat– Extension of period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64211) |
| `2026-12-17` | RBI | Uncategorized | High | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – The Gauhati Co-operative Urban Bank Ltd., Guwahati – Extension of period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64212) |
| `2026-12-17` | PFRDA | Pension & NPS | High | [Corrigendum- Request for Proposal for Appointment of Chartered Accountant or Cost Accountant Firm as Concurrent Auditor of PFRDA from January 2027 to September 2028](https://pfrda.org.in/w/corrigendum-request-for-proposal-for-appointment-of-chartered-accountant-or-cost-accountant-firm-as-concurrent-auditor-of-pfrda-from-january-2027-to-september-2028) |
| `2026-12-17` | PFRDA | Pension & NPS | High | [Corrigendum- Request for Proposal for Appointment of Chartered Accountant or Cost Accountant Firm as Concurrent Auditor of PFRDA from January 2027 to September 2028](https://www.pfrda.org.in/w/corrigendum-request-for-proposal-for-appointment-of-chartered-accountant-or-cost-accountant-firm-as-concurrent-auditor-of-pfrda-from-january-2027-to-september-2028) |
| `2026-12-17` | PFRDA | Pension & NPS | High | [Circular- Clarification on Charge Structure of CRAs under the pension schemes regulated by PFRDA](https://www.pfrda.org.in/w/circular-clarification-on-charge-structure-of-cras-under-the-pension-schemes-regulated-by-pfrda) |
| `2026-12-17` | RBI | Uncategorized | Low | [Result of the 14-day Variable Rate Repo (VRR) auction held on December 17, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64209) |
| `2026-12-17` | RBI | Uncategorized | Low | [Governor’s Interaction with MSMEs and Banks](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64214) |
<!-- CIRCULARS:END -->

## Local Usage

```bash
python sync_circulars.py
python -m unittest discover -s tests -v
```
