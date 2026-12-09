import unittest
from datetime import datetime, timezone

from sync_circulars import (
    assess_feed_freshness,
    classify_circular,
    detect_action_and_impact,
    detect_owner,
    extract_deadline_cue,
    is_noise_item,
    merge_archive,
    parse_ifsca_html,
    parse_pfrda_html,
    parse_pub_date,
    parse_rss_xml,
)


LABELED_FIXTURES = [
    ("Foreign Exchange Management (Debt Instruments) Amendment Regulations", "", "RBI", "FEMA & Forex"),
    ("Reserve Money as on December 04, 2026", "", "RBI", "Routine / Statistical"),
    ("Money Supply as on November 20, 2026", "", "RBI", "Routine / Statistical"),
    ("Government of India Treasury Bills Auction Result", "", "RBI", "Routine / Statistical"),
    ("Sovereign Gold Bond Scheme Premature Redemption Price", "", "RBI", "Routine / Statistical"),
    ("Master Direction on UPI and Prepaid Payment Instruments", "", "RBI", "UPI & Payments"),
    ("Master Direction on Know Your Customer (KYC) and V-CIP", "", "RBI", "Compliance & KYC"),
    ("Guidelines on Digital Lending and FLDG for NBFCs", "", "RBI", "Banking & NBFC"),
    ("Circular on Alternative Investment Funds (AIF) and Demat Holding", "", "SEBI", "Capital Markets / SEBI"),
    ("Annual Report Release on Macroeconomic Outlook", "", "RBI", "Uncategorized"),
]


SAMPLE_PFRDA_HTML = """
<a href="/en/web/pfrda/w/amendment-to-circular-kyc-nri">Amendment to Circular regarding KYC requirements for NRI NPS subscribers 28-10-2026</a>
<a href="/en/web/pfrda/w/tender-document-laptops">Tender Document: GeM Bid For 34 Laptops 27-11-2026</a>
"""

SAMPLE_IFSCA_HTML = """
<a href="https://ifsca.gov.in/Legal/Index?MId=DFLOIsPqR10=">Adherence to advisories and vulnerability notes issued by CERT-In</a>
"""


class TestComplianceRadar(unittest.TestCase):
    def test_labeled_classifier_precision(self) -> None:
        correct = 0
        for title, summary, reg, expected in LABELED_FIXTURES:
            got = classify_circular(title, summary, reg)
            if got == expected:
                correct += 1
            else:
                self.fail(f"Misclassified {title!r}: expected {expected!r}, got {got!r}")
        precision = correct / len(LABELED_FIXTURES)
        self.assertGreaterEqual(precision, 0.90)

    def test_noise_and_append_only_archive(self) -> None:
        self.assertTrue(is_noise_item("Money Supply Statistics", ""))
        self.assertFalse(is_noise_item("Master Direction on Payment Aggregators", ""))
        old = [{"id": "RBI::https://rbi.org.in/1", "regulator": "RBI", "link": "https://rbi.org.in/1", "published_date": "2026-11-01", "title": "Old", "impact_level": "High", "is_noise": False, "first_seen": "2026-11-01T00:00:00Z"}]
        inc = [{"id": "RBI::https://rbi.org.in/2", "regulator": "RBI", "link": "https://rbi.org.in/2", "published_date": "2026-12-08", "title": "New", "impact_level": "High", "is_noise": False, "first_seen": ""}]
        merged = merge_archive(old, inc, "2026-12-09T00:00:00Z")
        self.assertEqual(len(merged), 2)
        self.assertEqual(merged[0]["title"], "New")
        self.assertEqual(merged[1]["first_seen"], "2026-11-01T00:00:00Z")

    def test_freshness_health_detects_stale_feed(self) -> None:
        now = datetime(2026, 12, 9, tzinfo=timezone.utc)
        stale_items = [{"published_date": "2026-10-01"}]
        health = assess_feed_freshness("SEBI Updates", "SEBI", stale_items, now, max_stale_days=14)
        self.assertEqual(health["status"], "stale")

    def test_pfrda_ifsca_and_helpers(self) -> None:
        pfrda = parse_pfrda_html(SAMPLE_PFRDA_HTML, "2026-12-09T00:00:00Z")
        self.assertEqual(len(pfrda), 1)
        self.assertEqual(pfrda[0]["published_date"], "2026-10-28")
        ifsca = parse_ifsca_html(SAMPLE_IFSCA_HTML, "2026-12-09T00:00:00Z")
        self.assertEqual(len(ifsca), 1)
        self.assertEqual(detect_owner("VAPT and CERT-In", ""), "InfoSec & Engineering")
        self.assertEqual(parse_pub_date(""), "unknown")
        self.assertEqual(detect_action_and_impact("Money Supply", "", "RBI", True)[0], "Routine / Statistical")
        self.assertEqual(extract_deadline_cue("Effective from 01 Jan 2027", ""), "Effective from 01 Jan 2027")


if __name__ == "__main__":
    unittest.main()
