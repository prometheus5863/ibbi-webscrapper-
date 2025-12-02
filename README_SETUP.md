# IBBI NCLT Orders Web Scraper - Setup & Usage Guide

## Overview
This is a comprehensive Python script to scrape IBBI NCLT orders from the official website and extract detailed information from the associated PDF documents.

## Features

✅ **Multi-page Scraping**: Automatically handles pagination (`?page=1`, `?page=2`, etc.)
✅ **Order Data Extraction**: Captures order date, subject, remarks, and PDF links from tables
✅ **PDF Processing**: Downloads and processes PDFs to extract key information
✅ **Key Information Extraction**: Automatically identifies:
   - Corporate Debtor Name
   - Case/Petition Number
   - Order Date
   - NCLT Bench
   - IBC Status (Admitted, Resolution Plan Approved, Liquidation, etc.)
   - Order Type
   - Resolution Professional Name
   - Financial & Operational Creditors
   
✅ **Multiple Output Formats**: CSV and Excel (multi-sheet workbooks)
✅ **Error Handling & Logging**: Comprehensive logging for debugging
✅ **Server-Friendly**: Built-in delays between requests

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Required Libraries

```bash
pip install requests beautifulsoup4 pandas pdfplumber openpyxl
```

**Breakdown of packages:**
- `requests` - HTTP library for web requests
- `beautifulsoup4` - HTML parsing
- `pandas` - Data manipulation and CSV/Excel export
- `pdfplumber` - PDF text extraction
- `openpyxl` - Excel file creation

## Usage

### Basic Usage

```python
from ibbi_scraper import IBBIScraper

# Initialize scraper
scraper = IBBIScraper()

# Scrape orders from pages 1-5
scraper.scrape_all_pages(max_pages=5)

# Process PDFs (extract key information)
scraper.process_pdfs(max_pdfs=10)

# Save results
scraper.save_to_excel('ibbi_orders_complete.xlsx')
```

### Run as Script

```bash
python ibbi_scraper.py
```

This will:
1. Scrape 5 pages of orders
2. Process first 10 PDFs
3. Generate 3 output files:
   - `ibbi_orders.csv` - Summary of all orders
   - `ibbi_pdf_data.csv` - Detailed extracted PDF information
   - `ibbi_orders_complete.xlsx` - Combined Excel workbook with 2 sheets

### Advanced Usage

```python
scraper = IBBIScraper()

# Scrape specific number of pages
scraper.scrape_all_pages(max_pages=20)

# Process all PDFs
scraper.process_pdfs()  # No limit

# Save in different formats
scraper.save_to_csv('orders_summary.csv')
scraper.save_pdf_data_to_csv('pdf_details.csv')
scraper.save_to_excel('complete_report.xlsx')

# Access data directly
for order in scraper.orders_data:
    print(order['subject'], order['pdf_link'])

for pdf_info in scraper.pdf_data:
    print(pdf_info['corporate_debtor'], pdf_info['case_number'])
```

## Output Columns

### Orders Summary (ibbi_orders.csv)
| Column | Description |
|--------|-------------|
| order_date | Date of order |
| subject | Subject/Company name and case number |
| remarks | Order type (Admission, Resolution Plan, etc.) |
| pdf_link | Direct link to PDF document |

### PDF Data (ibbi_pdf_data.csv)
| Column | Description |
|--------|-------------|
| order_date | Order date from webpage |
| corporate_debtor | Company name in insolvency |
| case_number | CP(IB) case number |
| order_type | Type of order |
| ibc_status | Current status (Admitted, Liquidation, etc.) |
| remarks | Order remarks |
| resolution_professional | RP handling the case |
| bench | NCLT bench location |
| financial_creditor | Bank/lender initiating |
| operational_creditor | Operational creditor if applicable |
| pdf_url | PDF document URL |
| extraction_status | success/error status |

## Important Notes

⚠️ **Rate Limiting**: The script includes 1-2 second delays between requests. This is respectful to the server.

⚠️ **PDF Quality**: Extraction quality depends on PDF format. Scanned PDFs (images) may fail to extract text. In such cases, `extraction_status` will show error.

⚠️ **Regex Patterns**: Key information extraction uses regex patterns. Some orders may have different formats, resulting in `None` values. You can customize patterns in methods like:
   - `_extract_corporate_debtor()`
   - `_extract_case_number()`
   - etc.

⚠️ **Memory**: Processing many large PDFs (50+) may consume significant memory. Process in batches if needed.

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'pdfplumber'"

**Solution**: 
```bash
pip install pdfplumber --upgrade
```

### Issue: PDFs fail to extract text

**Possible causes**:
- Scanned PDF (image-based) - requires OCR
- PDF password protected
- Corrupted PDF

**Solution**: Check `extraction_status` field in output for error details

### Issue: Very slow performance

**Solutions**:
1. Reduce `max_pages` and `max_pdfs` parameters
2. Increase sleep delays if you're hitting rate limits
3. Process PDFs in separate batches

### Issue: Some fields are None/empty

**Reasons**:
- Different PDF format/layout
- Information not present in document
- Regex pattern doesn't match format

**Solution**: Customize regex patterns in the extraction methods

## Performance Tips

1. **First run**: Start with `max_pages=2, max_pdfs=5` to test
2. **Batch processing**: Process 20-50 PDFs at a time
3. **Resume capability**: The script doesn't have built-in resume, but you can modify it to skip already processed PDFs
4. **Parallel processing**: For advanced usage, you could use `concurrent.futures` to process multiple PDFs simultaneously

## Customization Examples

### Custom regex for corporate debtor

```python
def _extract_corporate_debtor(self, text):
    # Add your custom pattern
    match = re.search(r'YOUR_CUSTOM_PATTERN', text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return None
```

### Change output folder

```python
import os
os.makedirs('output_data', exist_ok=True)
scraper.save_to_excel('output_data/orders.xlsx')
```

### Filter by status

```python
resolved_cases = [
    case for case in scraper.pdf_data 
    if 'Resolution Plan' in case.get('ibc_status', '')
]
```

## Legal/Ethical Considerations

✅ Public data from official government website
✅ Includes reasonable delays (rate limiting)
✅ User-agent identification for transparency
✅ Complies with robots.txt (if present)

## Support & Debugging

**Enable verbose logging:**
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

**View extracted data:**
```python
import json
for item in scraper.pdf_data:
    print(json.dumps(item, indent=2, ensure_ascii=False))
```

## Future Enhancements

Possible improvements:
- [ ] Resume capability for interrupted runs
- [ ] Parallel PDF processing with asyncio
- [ ] OCR support for scanned PDFs (tesseract)
- [ ] Database storage (SQLite/PostgreSQL)
- [ ] Automated scheduled runs
- [ ] Email notifications on completion
- [ ] Data analysis/visualization dashboard

---

**Last Updated**: December 2025
**Compatible with**: Python 3.8+
**Status**: Production Ready
