# India-FinTech-Compliance-Radar

**Live, zero-secret RBI & SEBI regulatory radar for Indian FinTech, Payments, NBFC, and Compliance teams.**

Stop manually refreshing multiple regulator pages. This repository syncs official RBI and SEBI RSS feeds into one searchable dashboard, CSV export, and unified `feed.xml` RSS stream.

## Official Sources

- **RBI Notifications**: `https://www.rbi.org.in/notifications_rss.xml`
- **RBI Press Releases**: `https://www.rbi.org.in/pressreleases_rss.xml`
- **SEBI Updates**: `https://www.sebi.gov.in/sebirss.xml`

## Key Features

- **FinTech Taxonomy**: Auto-tags circulars into `UPI & Payments`, `Compliance & KYC`, `FEMA & Forex`, `Banking & NBFC`, `Capital Markets / SEBI`, and `General Regulatory`.
- **Unified RSS (`feed.xml`) + CSV (`compliance_circulars.csv`)**: Plug directly into Slack, Teams, Notion, or internal compliance trackers.
- **Zero-Secret Automation**: Runs purely on Python standard library + GitHub Actions every 6 hours.

## Latest Circulars

<!-- CIRCULARS:START -->
_Last synced: `2026-12-09T17:19:37Z` | Total circulars: **50** | All official feeds healthy_

| Date | Regulator | Category | Title |
| :--- | :--- | :--- | :--- |
| `2026-12-09` | RBI | General Regulatory | [Treasury Bills: Full Auction Result](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64156) |
| `2026-12-09` | RBI | UPI & Payments | [Second Meeting of Payments Regulatory Board](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64162) |
| `2026-12-09` | RBI | Compliance & KYC | [Reserve Money and Money Supply for the fortnight ended on November 30, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64157) |
| `2026-12-09` | RBI | Banking & NBFC | [Report of the Expert Committee on Quantum Secure and Adaptive Financial Ecosystem (Q-SAFE) on Quantum Technology](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64154) |
| `2026-12-09` | RBI | General Regulatory | [Premature redemption under Sovereign Gold Bond (SGB) Scheme - Redemption Price for premature redemption of SGB 2019-20 Series VII due on December 10, 2026](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64161) |
| `2026-12-09` | RBI | Banking & NBFC | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – The U.P Civil Secretariat Primary Co-operative Bank Ltd., Vidhan Bhawan, Lucknow, U.P – Extension of period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64160) |
| `2026-12-09` | RBI | Banking & NBFC | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – The Gujarat Rajya Karmachari Co-op. Bank Ltd., Ahmedabad – Extension of Period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64153) |
| `2026-12-09` | RBI | Banking & NBFC | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – Kanaka Pattana Sahakara Bank Niyamita, Davangere - Extension of Period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64158) |
| `2026-12-09` | RBI | Banking & NBFC | [Directions under Section 35A read with Section 56 of the Banking Regulation Act, 1949 – Amanath Co-operative Bank Ltd., Bangalore - Extension of Period](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64159) |
| `2026-12-09` | RBI | General Regulatory | [91-Day, 182-Day and 364-Day T-Bill Auction Result: Cut-off](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64155) |
| `2026-12-08` | RBI | UPI & Payments | [Foreign Exchange Management (Debt Instruments) (Fifth Amendment) Regulations, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13780&Mode=0) |
| `2026-12-04` | RBI | Banking & NBFC | [Standing Liquidity Facility for Primary Dealers](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13776&Mode=0) |
| `2026-12-04` | RBI | UPI & Payments | [Reserve Bank of India (Non-resident Investment in Debt Instruments) Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13779&Mode=0) |
| `2026-12-04` | RBI | FEMA & Forex | [Reserve Bank of India (Non-resident Investment in Debt Instruments) Directions, 2026](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13778&Mode=0) |
| `2026-12-04` | RBI | Banking & NBFC | [Penal Interest on shortfall in CRR and SLR requirements - Change in Bank Rate](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13777&Mode=0) |
<!-- CIRCULARS:END -->

## Local Usage

```bash
python sync_circulars.py
python -m unittest discover -s tests -v
```
