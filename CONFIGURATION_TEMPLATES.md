# IBBI Scraper - Configuration Templates

Use these templates for different scenarios and requirements.

## Template 1: Quick Test Run

**File:** `test_run.py`

```python
from ibbi_scraper import IBBIScraper

# Quick test to verify setup works
scraper = IBBIScraper()
scraper.scrape_all_pages(max_pages=1)
scraper.process_pdfs(max_pdfs=1)

print(f"Orders scraped: {len(scraper.orders_data)}")
print(f"PDFs processed: {len(scraper.pdf_data)}")

if scraper.orders_data:
    print("\nFirst order:")
    print(scraper.orders_data[0])

if scraper.pdf_data:
    print("\nFirst PDF data:")
    for key, val in scraper.pdf_data[0].items():
        if val and key != 'full_text':
            print(f"  {key}: {val}")
```

**Run:** `python test_run.py`

---

## Template 2: Comprehensive Data Collection

**File:** `collect_data.py`

```python
from ibbi_scraper import IBBIScraper
import json
from datetime import datetime

def run_comprehensive_collection():
    """Run comprehensive data collection with logging"""
    
    scraper = IBBIScraper()
    
    print("="*60)
    print("IBBI COMPREHENSIVE DATA COLLECTION")
    print(f"Started at: {datetime.now()}")
    print("="*60)
    
    # Phase 1: Scrape all available pages
    print("\n[Phase 1] Scraping all pages...")
    scraper.scrape_all_pages(max_pages=50)
    print(f"✓ Extracted {len(scraper.orders_data)} orders")
    
    # Save orders summary
    scraper.save_to_csv('output/01_orders_summary.csv')
    print("✓ Saved orders summary")
    
    # Phase 2: Process all PDFs
    print("\n[Phase 2] Processing all PDFs...")
    scraper.process_pdfs()  # Process all
    print(f"✓ Processed {len(scraper.pdf_data)} PDFs")
    
    # Save PDF data
    scraper.save_pdf_data_to_csv('output/02_pdf_details.csv')
    print("✓ Saved PDF details")
    
    # Phase 3: Save combined Excel
    print("\n[Phase 3] Creating Excel workbook...")
    scraper.save_to_excel('output/03_ibbi_complete_data.xlsx')
    print("✓ Saved Excel file")
    
    # Phase 4: Statistics
    print("\n[Phase 4] Generating statistics...")
    generate_statistics(scraper)
    
    print("\n" + "="*60)
    print(f"Completed at: {datetime.now()}")
    print("="*60)

def generate_statistics(scraper):
    """Generate and save statistics"""
    import pandas as pd
    
    if not scraper.pdf_data:
        return
    
    df = pd.DataFrame(scraper.pdf_data)
    
    stats = {
        'total_orders': len(scraper.orders_data),
        'total_pdfs_processed': len(scraper.pdf_data),
        'successful_extractions': len(df[df['extraction_status'] == 'success']),
        'failed_extractions': len(df[df['extraction_status'] != 'success']),
        'by_status': df['ibc_status'].value_counts().to_dict(),
        'by_bench': df['bench'].value_counts().to_dict(),
    }
    
    # Save statistics
    with open('output/statistics.json', 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"  Total orders: {stats['total_orders']}")
    print(f"  Total PDFs: {stats['total_pdfs_processed']}")
    print(f"  Successful: {stats['successful_extractions']}")
    print(f"  Failed: {stats['failed_extractions']}")

if __name__ == "__main__":
    import os
    os.makedirs('output', exist_ok=True)
    run_comprehensive_collection()
```

**Run:** `python collect_data.py`

---

## Template 3: Analysis & Reporting

**File:** `analyze_data.py`

```python
from ibbi_scraper import IBBIScraper
import pandas as pd
from collections import Counter

def analyze_and_report():
    """Analyze collected data and generate reports"""
    
    scraper = IBBIScraper()
    
    # Load from saved data
    print("Loading data...")
    scraper.scrape_all_pages(max_pages=10)
    scraper.process_pdfs(max_pdfs=50)
    
    df = pd.DataFrame(scraper.pdf_data)
    
    # Analysis 1: Companies by status
    print("\n" + "="*60)
    print("ANALYSIS: Companies by IBC Status")
    print("="*60)
    status_counts = df['ibc_status'].value_counts()
    for status, count in status_counts.items():
        print(f"  {status}: {count}")
    
    # Analysis 2: Geographic distribution
    print("\n" + "="*60)
    print("ANALYSIS: Geographic Distribution (by Bench)")
    print("="*60)
    bench_counts = df['bench'].value_counts()
    for bench, count in bench_counts.items():
        if bench:
            print(f"  {bench}: {count}")
    
    # Analysis 3: Successful vs Failed extraction
    print("\n" + "="*60)
    print("ANALYSIS: Data Extraction Success Rate")
    print("="*60)
    success = len(df[df['extraction_status'] == 'success'])
    total = len(df)
    rate = (success / total * 100) if total > 0 else 0
    print(f"  Success: {success}/{total} ({rate:.1f}%)")
    
    # Analysis 4: Top resolution professionals
    print("\n" + "="*60)
    print("ANALYSIS: Top 10 Resolution Professionals")
    print("="*60)
    rps = df['resolution_professional'].dropna()
    if len(rps) > 0:
        top_rps = rps.value_counts().head(10)
        for rp, count in top_rps.items():
            print(f"  {rp}: {count}")
    
    # Analysis 5: Companies with multiple cases
    print("\n" + "="*60)
    print("ANALYSIS: Companies with Multiple Cases")
    print("="*60)
    debtors = df['corporate_debtor'].dropna()
    debtor_counts = Counter(debtors)
    multiple = {d: c for d, c in debtor_counts.items() if c > 1}
    for debtor, count in sorted(multiple.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {debtor}: {count} cases")
    
    # Save analysis report
    report = {
        'status_distribution': status_counts.to_dict(),
        'bench_distribution': bench_counts.to_dict(),
        'extraction_rate': f"{rate:.1f}%",
        'total_debtors': len(debtor_counts),
        'unique_rps': len(rps.unique()) if len(rps) > 0 else 0,
    }
    
    import json
    with open('analysis_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    
    print("\n✓ Report saved to analysis_report.json")

if __name__ == "__main__":
    analyze_and_report()
```

**Run:** `python analyze_data.py`

---

## Template 4: Batch Processing with Resume

**File:** `batch_process.py`

```python
from ibbi_scraper import IBBIScraper
import pickle
import os

class BatchProcessor:
    """Process data in batches with resume capability"""
    
    def __init__(self, checkpoint_file='checkpoint.pkl'):
        self.checkpoint_file = checkpoint_file
        self.scraper = IBBIScraper()
        self.load_checkpoint()
    
    def load_checkpoint(self):
        """Load previous progress if available"""
        if os.path.exists(self.checkpoint_file):
            with open(self.checkpoint_file, 'rb') as f:
                data = pickle.load(f)
                self.scraper.orders_data = data.get('orders_data', [])
                self.scraper.pdf_data = data.get('pdf_data', [])
                print(f"✓ Loaded checkpoint: {len(self.scraper.orders_data)} orders, {len(self.scraper.pdf_data)} PDFs")
    
    def save_checkpoint(self):
        """Save progress"""
        with open(self.checkpoint_file, 'wb') as f:
            pickle.dump({
                'orders_data': self.scraper.orders_data,
                'pdf_data': self.scraper.pdf_data
            }, f)
        print("✓ Checkpoint saved")
    
    def process_in_batches(self, total_pages=100, batch_size=10, pdfs_per_batch=20):
        """Process pages and PDFs in batches"""
        
        start_page = len(self.scraper.orders_data) // 20 + 1  # Approximate
        
        # Process pages in batches
        for batch in range(start_page, total_pages, batch_size):
            print(f"\nProcessing pages {batch}-{batch+batch_size-1}...")
            self.scraper.scrape_all_pages(max_pages=batch_size)
            self.save_checkpoint()
        
        # Process PDFs in batches
        processed = len(self.scraper.pdf_data)
        total_to_process = len(self.scraper.orders_data)
        
        while processed < total_to_process:
            print(f"\nProcessing PDFs ({processed}/{total_to_process})...")
            self.scraper.process_pdfs(max_pdfs=pdfs_per_batch)
            processed = len(self.scraper.pdf_data)
            self.save_checkpoint()
        
        # Final save
        self.scraper.save_to_excel('batch_processed_data.xlsx')
        print("\n✓ All batches completed")

if __name__ == "__main__":
    processor = BatchProcessor()
    processor.process_in_batches(total_pages=50, batch_size=5, pdfs_per_batch=10)
```

**Run:** `python batch_process.py`

---

## Template 5: Filter & Export Specific Data

**File:** `export_filtered.py`

```python
from ibbi_scraper import IBBIScraper
import pandas as pd

def export_specific_categories():
    """Export specific categories of data"""
    
    scraper = IBBIScraper()
    scraper.scrape_all_pages(max_pages=10)
    scraper.process_pdfs(max_pdfs=30)
    
    df = pd.DataFrame(scraper.pdf_data)
    
    # Filter 1: All Resolution Plan Approvals
    if not df.empty:
        resolution_plans = df[
            df['ibc_status'].str.contains('Resolution Plan', na=False)
        ].copy()
        resolution_plans.to_csv('export_resolution_plans.csv', index=False)
        print(f"✓ Exported {len(resolution_plans)} resolution plans")
        
        # Filter 2: All Liquidations
        liquidations = df[
            df['ibc_status'].str.contains('Liquidation', na=False)
        ].copy()
        liquidations.to_csv('export_liquidations.csv', index=False)
        print(f"✓ Exported {len(liquidations)} liquidation cases")
        
        # Filter 3: By specific bench
        mumbai = df[
            df['bench'].str.contains('Mumbai', na=False)
        ].copy()
        mumbai.to_csv('export_mumbai_cases.csv', index=False)
        print(f"✓ Exported {len(mumbai)} Mumbai bench cases")
        
        # Filter 4: Successful extractions only
        successful = df[
            df['extraction_status'] == 'success'
        ].copy()
        successful.to_excel('export_successful_extractions.xlsx', index=False)
        print(f"✓ Exported {len(successful)} successfully extracted PDFs")
        
        # Filter 5: Create summary by order type
        summary_by_type = df.groupby('order_type').agg({
            'corporate_debtor': 'count',
            'bench': lambda x: x.mode()[0] if len(x.mode()) > 0 else None
        }).rename(columns={'corporate_debtor': 'count'})
        summary_by_type.to_csv('export_summary_by_type.csv')
        print(f"✓ Exported summary by order type")

if __name__ == "__main__":
    export_specific_categories()
```

**Run:** `python export_filtered.py`

---

## Template 6: Scheduled Daily Updates

**File:** `scheduled_update.py`

```python
from ibbi_scraper import IBBIScraper
from datetime import datetime
import os

def scheduled_update():
    """Run daily scheduled update"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create dated output folder
    output_dir = f"data/run_{timestamp}"
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"[{datetime.now()}] Starting scheduled update...")
    
    try:
        scraper = IBBIScraper()
        
        # Scrape
        scraper.scrape_all_pages(max_pages=20)
        
        # Process
        scraper.process_pdfs(max_pdfs=50)
        
        # Save
        scraper.save_to_excel(f"{output_dir}/ibbi_data_{timestamp}.xlsx")
        scraper.save_to_csv(f"{output_dir}/orders_{timestamp}.csv")
        scraper.save_pdf_data_to_csv(f"{output_dir}/pdfs_{timestamp}.csv")
        
        # Log success
        with open("scraper.log", "a") as log:
            log.write(f"[{timestamp}] SUCCESS - Orders: {len(scraper.orders_data)}, PDFs: {len(scraper.pdf_data)}\n")
        
        print(f"[{datetime.now()}] Update completed successfully")
        
    except Exception as e:
        # Log error
        with open("scraper.log", "a") as log:
            log.write(f"[{timestamp}] ERROR - {str(e)}\n")
        
        print(f"[{datetime.now()}] Update failed: {e}")

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    scheduled_update()
```

**Windows Scheduled Task:**
1. Open Task Scheduler
2. Create Basic Task
3. Set to run: `python scheduled_update.py`
4. Set trigger: Daily (your preferred time)
5. Set action: Start a program → python.exe

---

## Template 7: Data Quality Checks

**File:** `quality_check.py`

```python
from ibbi_scraper import IBBIScraper
import pandas as pd

def quality_check():
    """Perform data quality checks"""
    
    scraper = IBBIScraper()
    scraper.scrape_all_pages(max_pages=10)
    scraper.process_pdfs(max_pdfs=30)
    
    df = pd.DataFrame(scraper.pdf_data)
    
    print("\n" + "="*60)
    print("DATA QUALITY REPORT")
    print("="*60)
    
    checks = {
        'Total Records': len(df),
        'Records with Corporate Debtor': df['corporate_debtor'].notna().sum(),
        'Records with Case Number': df['case_number'].notna().sum(),
        'Records with Order Date': df['order_date'].notna().sum(),
        'Records with Order Type': df['order_type'].notna().sum(),
        'Records with IBC Status': df['ibc_status'].notna().sum(),
        'Records with Bench': df['bench'].notna().sum(),
        'Successful Extractions': (df['extraction_status'] == 'success').sum(),
        'Failed Extractions': (df['extraction_status'] != 'success').sum(),
    }
    
    for check, count in checks.items():
        pct = (count / len(df) * 100) if len(df) > 0 else 0
        status = "✓" if pct >= 80 else "!" if pct >= 50 else "✗"
        print(f"{status} {check}: {count} ({pct:.1f}%)")
    
    # Find null values
    print("\n" + "="*60)
    print("MISSING DATA DETAILS")
    print("="*60)
    nulls = df.isnull().sum()
    for col, count in nulls[nulls > 0].items():
        print(f"  {col}: {count} missing")
    
    print("\n✓ Quality check completed")

if __name__ == "__main__":
    quality_check()
```

**Run:** `python quality_check.py`

---

## How to Use These Templates

1. **Copy template file** to your project folder
2. **Install dependencies** (if not already done): `pip install requests beautifulsoup4 pandas pdfplumber openpyxl`
3. **Run template**: `python template_file.py`
4. **Check output files** in the same directory

---

**Recommended Order to Run:**
1. Template 1 (test_run.py) - verify setup
2. Template 2 (collect_data.py) - gather data
3. Template 3 (analyze_data.py) - analyze
4. Template 7 (quality_check.py) - check quality
5. Templates 4-6 - use for specific needs
