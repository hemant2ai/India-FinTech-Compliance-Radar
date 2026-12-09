import unittest

from sync_circulars import (
    deduplicate_and_sort,
    detect_action_and_impact,
    detect_entities,
    detect_owner,
    extract_deadline_cue,
    parse_ifsca_html,
    parse_pfrda_html,
    parse_pub_date,
    parse_rss_xml,
)


SAMPLE_RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>RBI Notifications</title>
    <item>
      <title>Master Direction on UPI and Prepaid Payment Instruments</title>
      <link>https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=1001</link>
      <description>&lt;p&gt;Effective from 01 Jan 2027 for NPCI and PPI issuers.&lt;/p&gt;</description>
      <pubDate>Tue, 08 Dec 2026 10:30:00 GMT</pubDate>
    </item>
    <item>
      <title>Master Direction on UPI and Prepaid Payment Instruments</title>
      <link>https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=1001/</link>
      <description>Duplicate link with trailing slash</description>
      <pubDate>Tue, 08 Dec 2026 10:30:00 GMT</pubDate>
    </item>
    <item>
      <title>Guidelines on Digital Lending for NBFCs</title>
      <link>https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=1002</link>
      <description>FLDG and co-lending disclosures</description>
      <pubDate></pubDate>
    </item>
  </channel>
</rss>"""

SAMPLE_PFRDA_HTML = """
<a href="/en/web/pfrda/w/amendment-to-circular-kyc-nri">Amendment to Circular regarding KYC requirements for NRI NPS subscribers 28-10-2026</a>
<a href="/en/web/pfrda/w/tender-document-laptops">Tender Document: GeM Bid For 34 Laptops 27-11-2026</a>
"""

SAMPLE_IFSCA_HTML = """
<a href="https://ifsca.gov.in/Legal/Index?MId=DFLOIsPqR10=">Adherence to advisories and vulnerability notes issued by CERT-In</a>
<a href="https://ifsca.gov.in/PressRelease/Index?MId=oqT036SQBVw=">Advisory on Digital Platforms for IFSC related financial services</a>
"""


class TestComplianceRadar(unittest.TestCase):
    def test_parse_rss_enrichment_and_dedupe(self) -> None:
        parsed = parse_rss_xml(SAMPLE_RSS, "RBI", "RBI Notifications")
        self.assertEqual(len(parsed), 3)
        deduped = deduplicate_and_sort(parsed)
        self.assertEqual(len(deduped), 2)
        first = deduped[0]
        self.assertEqual(first["published_date"], "2026-12-08")
        self.assertEqual(first["impact_level"], "High")
        self.assertIn("Payment Aggregators / PPI", first["applicable_entities"])
        self.assertIn("Effective from", first["deadline_cue"])

    def test_parse_pfrda_filters_tenders(self) -> None:
        items = parse_pfrda_html(SAMPLE_PFRDA_HTML)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["regulator"], "PFRDA")
        self.assertEqual(items[0]["published_date"], "2026-10-28")
        self.assertEqual(items[0]["action_owner"], "Operations & KYC")

    def test_parse_ifsca_and_owner_routing(self) -> None:
        items = parse_ifsca_html(SAMPLE_IFSCA_HTML)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["regulator"], "IFSCA")
        self.assertEqual(items[0]["action_owner"], "InfoSec & Engineering")
        self.assertIn("GIFT City / IFSCA Entities", detect_entities(items[0]["title"], "", "IFSCA"))

    def test_helpers(self) -> None:
        self.assertEqual(parse_pub_date("28-10-2026"), "2026-10-28")
        self.assertEqual(parse_pub_date(""), "unknown")
        self.assertEqual(detect_action_and_impact("Draft consultation paper", "", "SEBI")[0], "Consultation / Draft")
        self.assertEqual(detect_owner("VAPT and SOC controls", ""), "InfoSec & Engineering")
        self.assertEqual(extract_deadline_cue("No date here", ""), "Check circular text")


if __name__ == "__main__":
    unittest.main()
