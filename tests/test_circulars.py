import unittest

from sync_circulars import (
    classify_circular,
    deduplicate_and_sort,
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
      <description>&lt;p&gt;Updated NPCI and PPI limits.&lt;/p&gt;</description>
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


class TestComplianceRadar(unittest.TestCase):
    def test_parse_and_deduplicate(self) -> None:
        parsed = parse_rss_xml(SAMPLE_RSS, "RBI", "RBI Notifications")
        self.assertEqual(len(parsed), 3)
        deduped = deduplicate_and_sort(parsed)
        self.assertEqual(len(deduped), 2)
        self.assertEqual(deduped[0]["published_date"], "2026-12-08")
        self.assertEqual(deduped[0]["category"], "UPI & Payments")
        self.assertEqual(deduped[1]["published_date"], "unknown")
        self.assertEqual(deduped[1]["category"], "Banking & NBFC")

    def test_parse_pub_date_fallback(self) -> None:
        self.assertEqual(parse_pub_date(""), "unknown")
        self.assertEqual(parse_pub_date("not-a-date"), "unknown")
        self.assertEqual(parse_pub_date("2026-12-01T00:00:00Z"), "2026-12-01")

    def test_classify_sebi_default(self) -> None:
        self.assertEqual(
            classify_circular("Circular on Market Infrastructure", "Updates", "SEBI"),
            "Capital Markets / SEBI",
        )


if __name__ == "__main__":
    unittest.main()
