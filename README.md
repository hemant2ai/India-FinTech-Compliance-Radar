# India-FinTech-Compliance-Radar

**Multi-regulator Indian compliance triage workbench across RBI, SEBI, PFRDA, and IFSCA.**

Built for Compliance Officers, Legal Counsel, Risk Leads, and FinTech Founders — going beyond raw headlines to give you **entity applicability**, **impact triage**, **internal team owner routing**, **browser-persisted review status**, and **audit-ready CSV exports**.

## Live Official Sources Tracked

- **RBI**: `https://www.rbi.org.in/notifications_rss.xml` & `https://www.rbi.org.in/pressreleases_rss.xml`
- **SEBI**: `https://www.sebi.gov.in/sebirss.xml`
- **PFRDA**: `https://www.pfrda.org.in/` (Circulars, Amendments & Press Releases)
- **IFSCA (GIFT City)**: `https://ifsca.gov.in/` (Legal Directives & Press Releases)
- **Direct Desk Links in UI**: IRDAI, NPCI UPI Circulars, FIU-IND (PMLA), CERT-In Advisories, and RBI Master Directions.

## Professional Compliance Features

- **Applicability Matrix**: Filters circulars by regulated license (`Payment Aggregators / PPI`, `NBFCs & Digital Lenders`, `Banks (SCBs / SFBs)`, `Capital Markets (Brokers / AIF / MF)`, `Pension & NPS (PoPs / CRAs)`, `GIFT City / IFSCA Entities`).
- **Action Triage & Owner Routing**: Tags `Mandatory / Direction`, `Amendment`, `Enforcement / Penalty`, and `Consultation / Draft`, and routes suggested owners (`InfoSec & Engineering`, `Risk & Credit`, `Operations & KYC`, `Finance & Treasury`, `Legal & Compliance`).
- **Compliance Brief & Audit Export**: Track `Unreviewed -> Under Review -> Applicable — Action Needed -> Compliant / Closed` in your browser and export an audit-ready CSV with your internal notes.
- **Unified RSS (`feed.xml`) + Zero-Secret Automation**: Runs purely on Python stdlib + GitHub Actions every 6 hours.

## Latest Circulars

<!-- CIRCULARS:START -->
_Last synced: `2026-12-09T17:36:20Z` | Total circulars: **76** | Healthy feeds: **5/5**_

| Date | Regulator | Impact | Applicability | Title |
| :--- | :--- | :--- | :--- | :--- |
| `2026-12-09` | RBI | High | Banks (SCBs / SFBs) | [Report of the Expert Committee on Quantum Secure and Adaptive Financial Ecosystem (Q-SAFE) on Quantum Technology](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64154) |
| `2026-12-09` | RBI | High | All Regulated Entities | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – The U.P Civil Secretariat Primary Co-operative Bank Ltd., Vidhan Bhawan, Lucknow, U.P – Extension of period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64160) |
| `2026-12-09` | RBI | High | All Regulated Entities | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – The Gujarat Rajya Karmachari Co-op. Bank Ltd., Ahmedabad – Extension of Period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64153) |
| `2026-12-09` | RBI | High | All Regulated Entities | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – Kanaka Pattana Sahakara Bank Niyamita, Davangere - Extension of Period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64158) |
| `2026-12-09` | RBI | High | All Regulated Entities | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – Amanath Co-operative Bank Ltd., Bangalore - Extension of Period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64159) |
| `2026-12-09` | RBI | Low | All Regulated Entities | [Treasury Bills: Full Auction Result](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64156) |
| `2026-12-09` | RBI | Low | Banks (SCBs / SFBs) | [Second Meeting of Payments Regulatory Board](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64162) |
| `2026-12-09` | RBI | Low | All Regulated Entities | [Reserve Money and Money Supply for the fortnight ended on November 30, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64157) |
| `2026-12-09` | RBI | Low | GIFT City / IFSCA Entities | [Premature redemption under Sovereign Gold Bond (SGB) Scheme - Redemption Price for premature redemption of SGB 2019-20 Series VII due on December 10, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64161) |
| `2026-12-09` | RBI | Low | All Regulated Entities | [91-Day, 182-Day and 364-Day T-Bill Auction Result: Cut-off](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64155) |
| `2026-12-08` | RBI | High | Pension & NPS (PoPs / CRAs) | [Foreign Exchange Management (Debt Instruments) (Fifth Amendment) Regulations, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13780&Mode=0) |
| `2026-12-04` | RBI | High | Banks (SCBs / SFBs) | [Standing Liquidity Facility for Primary Dealers](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13776&Mode=0) |
| `2026-12-04` | RBI | High | Banks (SCBs / SFBs), Capital Markets (Brokers / AIF / MF) | [Reserve Bank of India (Non-resident Investment in Debt Instruments) Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13779&Mode=0) |
| `2026-12-04` | RBI | High | Banks (SCBs / SFBs) | [Reserve Bank of India (Non-resident Investment in Debt Instruments) Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13778&Mode=0) |
| `2026-12-04` | RBI | High | Banks (SCBs / SFBs) | [Penal Interest on shortfall in CRR and SLR requirements - Change in Bank Rate](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13777&Mode=0) |
<!-- CIRCULARS:END -->

## Local Usage

```bash
python sync_circulars.py
python -m unittest discover -s tests -v
```
