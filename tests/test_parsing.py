"""Offline tests: no network. They pin down what the parsers do with known input."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from bs4 import BeautifulSoup
from ibbi_scraper import IBBIScraper

LISTING = """
<table>
 <tr><th>Date of Order</th><th>Subject</th><th>Remarks</th></tr>
 <tr><td>28-11-2025</td><td><a href="/uploads/order/abc123.pdf">In the matter of Example Steel Pvt Ltd</a></td><td>Admission</td></tr>
 <tr><td>27-11-2025</td><td>In the matter of No Link Traders</td><td>Liquidation</td></tr>
 <tr><td>only one cell</td></tr>
</table>"""

ORDER_TEXT = """NATIONAL COMPANY LAW TRIBUNAL, MUMBAI BENCH
CP (IB) No. 1234/MB/2024
In the matter of Example Steel Private Limited (Corporate Debtor)
Order dated 14th March 2025
The Resolution Plan is hereby Approved by this Tribunal."""


def scraper():
    return IBBIScraper()


def test_listing_rows_and_links():
    rows = scraper().extract_order_data(BeautifulSoup(LISTING, "html.parser"))
    assert len(rows) == 2                       # the malformed row is skipped
    assert rows[0]["order_date"] == "28-11-2025"
    assert rows[0]["pdf_link"] == "https://ibbi.gov.in/uploads/order/abc123.pdf"
    assert rows[0]["remarks"] == "Admission"
    assert rows[1]["pdf_link"] is None


def test_page_without_table_gives_nothing():
    assert scraper().extract_order_data(BeautifulSoup("<p>maintenance</p>", "html.parser")) == []


def test_fields_from_order_text():
    s = scraper()
    assert s._extract_case_number(ORDER_TEXT) == "1234/MB/2024"
    assert s._extract_corporate_debtor(ORDER_TEXT) == "Example Steel Private Limited"
    assert s._extract_order_date(ORDER_TEXT) == "14th March 2025"
    assert s._extract_ibc_status(ORDER_TEXT) == "Resolution Plan Approved"
    assert "National Company Law Tribunal".lower() in s._extract_bench(ORDER_TEXT).lower()


def test_missing_fields_are_none_not_guesses():
    s = scraper()
    blank = "This page intentionally left blank."
    assert s._extract_case_number(blank) is None
    assert s._extract_ibc_status(blank) is None
    assert s._extract_corporate_debtor("the abcd: company list") is None   # 'cd:' inside a word is not a Corporate Debtor label
