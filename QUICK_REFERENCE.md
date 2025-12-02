# IBBI Scraper - Quick Reference & Examples

## Installation (One-time setup)

```bash
# Navigate to your project folder
cd /path/to/your/project

# Install required packages
pip install requests beautifulsoup4 pandas pdfplumber openpyxl
```

## Quick Start (Copy-Paste Ready)

### Option 1: Run as standalone script
```bash
python ibbi_scraper.py
```
This scrapes 5 pages and processes 10 PDFs by default.

### Option 2: Run from Python interpreter/Jupyter

```python
from ibbi_scraper import IBBIScraper

# Create scraper instance
scraper = IBBIScraper()

# Step 1: Scrape all pages
print("Step 1: Scraping orders...")
scraper.scrape_all_pages(max_pages=5)
print(f"✓ Extracted {len(scraper.orders_data)} orders")

# Step 2: Process PDFs
print("\nStep 2: Processing PDFs...")
scraper.process_pdfs(max_pdfs=10)
print(f"✓ Processed {len(scraper.pdf_data)} PDFs")

# Step 3: Save results
print("\nStep 3: Saving results...")
scraper.save_to_excel('ibbi_orders_complete.xlsx')
print("✓ All done!")
```

## Common Use Cases

### Use Case 1: Get all orders from first page only

```python
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=1)

# Convert to DataFrame for easy viewing
import pandas as pd
df = pd.DataFrame(scraper.orders_data)
print(df.to_string())
```

### Use Case 2: Download and process all PDFs (all pages)

```python
scraper = IBBIScraper()

# Scrape all pages
scraper.scrape_all_pages(max_pages=50)  # Increase as needed

# Process ALL PDFs
scraper.process_pdfs()  # No limit

# Save to Excel
scraper.save_to_excel('complete_ibbi_data.xlsx')
```

### Use Case 3: Extract specific information

```python
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=5)
scraper.process_pdfs(max_pdfs=20)

# Get all liquidation cases
liquidation_cases = [
    case for case in scraper.pdf_data 
    if case.get('ibc_status') and 'Liquidation' in case['ibc_status']
]

print(f"Found {len(liquidation_cases)} liquidation cases")
for case in liquidation_cases:
    print(f"  - {case['corporate_debtor']}: {case['case_number']}")
```

### Use Case 4: Get companies by specific NCLT bench

```python
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=10)
scraper.process_pdfs(max_pdfs=50)

# Filter by bench
mumbai_cases = [
    case for case in scraper.pdf_data 
    if case.get('bench') and 'Mumbai' in case['bench']
]

print(f"Mumbai bench: {len(mumbai_cases)} cases")
```

### Use Case 5: Export to CSV for further analysis

```python
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=5)
scraper.process_pdfs(max_pdfs=10)

# Save orders summary
scraper.save_to_csv('orders_summary.csv')

# Save detailed PDF data
scraper.save_pdf_data_to_csv('pdf_details.csv')

# Now open in Excel or analyze with pandas
import pandas as pd
df = pd.read_csv('pdf_details.csv')
print(df.columns.tolist())
```

## Debugging Tips

### See what's being extracted

```python
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=1)

# Print first order
print("First Order:")
print(scraper.orders_data[0])

# Pretty print
import json
print(json.dumps(scraper.orders_data[0], indent=2, ensure_ascii=False))
```

### Check PDF extraction status

```python
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=2)
scraper.process_pdfs(max_pdfs=5)

# See extraction results
for pdf in scraper.pdf_data:
    status = pdf.get('extraction_status', 'unknown')
    debtor = pdf.get('corporate_debtor', 'N/A')
    print(f"{status:8} | {debtor}")
```

### Filter by extraction success

```python
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=5)
scraper.process_pdfs(max_pdfs=20)

# Get only successfully extracted PDFs
successful = [
    case for case in scraper.pdf_data 
    if case.get('extraction_status') == 'success'
]

print(f"Successfully extracted: {len(successful)} / {len(scraper.pdf_data)}")
```

## Parameter Guide

### scrape_all_pages(max_pages)
- `max_pages=1` - Just first page (~20 orders)
- `max_pages=5` - First 5 pages (~100 orders) - **Default, good for testing**
- `max_pages=20` - Comprehensive (~400 orders)
- `max_pages=100` - Full dataset (if available)

### process_pdfs(max_pdfs)
- `max_pdfs=1` - Process 1 PDF (test run)
- `max_pdfs=10` - Process 10 PDFs - **Default**
- `max_pdfs=None` - Process ALL PDFs extracted

## Performance Expectations

| Operation | Time | Notes |
|-----------|------|-------|
| Scrape 5 pages | ~10 seconds | Includes delays |
| Process 10 PDFs | ~30-60 seconds | Depends on PDF size |
| Full run (5 pages + 10 PDFs) | ~1-2 minutes | Single-threaded |
| Save to Excel | ~5 seconds | Depends on size |

## Output Files Explained

### ibbi_orders.csv
Summary of all orders from webpage tables
```
Columns: order_date, subject, remarks, pdf_link
Rows: Number of orders scraped
```

### ibbi_pdf_data.csv
Detailed information extracted from PDFs
```
Columns: order_date, corporate_debtor, case_number, order_type, ibc_status, 
         remarks, resolution_professional, bench, financial_creditor, 
         operational_creditor, extraction_status
Rows: Number of PDFs processed
```

### ibbi_orders_complete.xlsx
Combined Excel workbook with 2 sheets:
- Sheet 1: "Orders Summary" - same as ibbi_orders.csv
- Sheet 2: "PDF Data" - same as ibbi_pdf_data.csv

## Common Issues & Solutions

### ❌ Error: "No module named 'pdfplumber'"
```bash
pip install pdfplumber
```

### ❌ Error: "ModuleNotFoundError: No module named 'requests'"
```bash
pip install requests beautifulsoup4 pandas pdfplumber openpyxl
```

### ❌ PDFs showing "error" status
- Check internet connection
- Check if PDF URL is valid
- Some PDFs might be scanned images (requires OCR)

### ❌ Extraction showing None for corporate_debtor
- PDF format might be different
- Company name might use different terminology
- Regex pattern doesn't match that PDF's format

### ❌ Very slow extraction
- This is normal for many PDFs
- Try reducing max_pdfs
- You can process in batches and save separately

## Advanced: Custom Filtering

```python
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=10)
scraper.process_pdfs(max_pdfs=30)

# Get resolution plans approved after Nov 2025
import pandas as pd
df = pd.DataFrame(scraper.pdf_data)

# Filter
resolution_plans = df[
    (df['ibc_status'].str.contains('Resolution Plan', na=False)) &
    (df['order_date'].str.contains('Nov', na=False))
]

print(f"Found {len(resolution_plans)} resolution plans from Nov")
print(resolution_plans[['corporate_debtor', 'order_date', 'case_number']])
```

## Advanced: Export to different formats

```python
import pandas as pd

# Load the CSV data
df = pd.read_csv('ibbi_pdf_data.csv')

# Export to Excel with formatting
with pd.ExcelWriter('ibbi_formatted.xlsx', engine='openpyxl') as writer:
    df.to_excel(writer, sheet_name='Data', index=False)
    
    # Get the xlsxwriter workbook to add formatting
    workbook = writer.book
    worksheet = writer.sheets['Data']
    worksheet.column_dimensions['A'].width = 15
    worksheet.column_dimensions['B'].width = 25
    worksheet.column_dimensions['C'].width = 20

# Export to JSON for web/API use
df.to_json('ibbi_data.json', orient='records', ensure_ascii=False)

# Export to HTML table
df.to_html('ibbi_table.html')
```

## Scheduling Runs (Windows Task Scheduler)

Create `run_scraper.bat`:
```batch
@echo off
cd C:\path\to\project
python ibbi_scraper.py
echo Scraping complete at %date% %time% >> scraper_log.txt
```

Then schedule in Windows Task Scheduler to run daily.

## Next Steps

1. ✅ Run the basic script first: `python ibbi_scraper.py`
2. ✅ Check the generated Excel file
3. ✅ Increase max_pages and max_pdfs for more data
4. ✅ Customize regex patterns if needed
5. ✅ Set up scheduled runs for regular updates

---

**Need Help?** Check extraction_status field in output for error details and logs for more information.
