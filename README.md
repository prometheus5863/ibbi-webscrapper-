# IBBI NCLT Orders Scraper

Reads the NCLT orders listing on the Insolvency and Bankruptcy Board of India site (`ibbi.gov.in/en/orders/nclt`), downloads the order PDFs and pulls the fields an insolvency professional looks for first: corporate debtor, case number, order date, bench, stage and the parties.

Written for an insolvency firm that was doing this by hand. Its successor, with a daily schedule and a web portal, is [`form-g-aarsh`](https://github.com/prometheus5863/form-g-aarsh).

## Use

```bash
pip install -r requirements.txt
python ibbi_scraper.py                     # 5 listing pages, 10 PDFs, into ./output
python ibbi_scraper.py --pages 20 --pdfs 0 # listing only, no PDF downloads
python ibbi_scraper.py --help
```

| Output | Contents |
| --- | --- |
| `output/ibbi_orders.csv` | one row per order: date, subject, remarks, PDF link |
| `output/ibbi_pdf_data.csv` | one row per parsed PDF with the extracted fields |
| `output/ibbi_orders_complete.xlsx` | both of the above as sheets |

## How it works

1. **Listing** (`extract_order_data`): fetches each page with `requests`, reads the orders table with BeautifulSoup and resolves the PDF link.
2. **PDF text** (`extract_pdf_data`): downloads each PDF and reads its first pages with `pdfplumber`.
3. **Fields** (`_extract_*`): a short list of regular expressions per field, tried in order. A field that matches nothing is left empty rather than guessed.

The scraper pauses between requests. Keep `--pages` and `--pdfs` modest: this is a public government site.

## Tests

```bash
pip install pytest && pytest      # 4 tests, no network
```

They run the listing parser on a saved table and the field extractors on a sample order.

## Limits

- Field extraction is pattern matching on free text. Orders are written by many benches in many styles, so expect gaps and check anything that matters against the PDF.
- Scanned PDFs have no text layer and come back empty; there is no OCR.
- The listing parser reads columns by position. If IBBI reorders the table it needs updating (`form-g-aarsh` classifies cells by content for this reason).
- Last run against the live site in December 2025.
