"""
IBBI NCLT Orders Web Scraper
Scrapes NCLT orders from IBBI website and extracts detailed information from PDFs
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import pdfplumber
import re
import time
import os
from urllib.parse import urljoin
from typing import List, Dict, Optional
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class IBBIScraper:
    def __init__(self, base_url="https://ibbi.gov.in/en/orders/nclt"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.orders_data = []
        self.pdf_data = []
    
    def fetch_page(self, page_num: int = 1) -> Optional[BeautifulSoup]:
        """Fetch a single page and return BeautifulSoup object"""
        try:
            url = self.base_url if page_num == 1 else f"{self.base_url}?page={page_num}"
            logger.info(f"Fetching: {url}")
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            logger.error(f"Error fetching page {page_num}: {e}")
            return None
    
    def extract_order_data(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract order data from table in the page"""
        orders = []
        
        try:
            # Find the main table
            table = soup.find('table')
            if not table:
                logger.warning("No table found in page")
                return orders
            
            rows = table.find_all('tr')[1:]  # Skip header row
            
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 3:
                    order_date = cols[0].get_text(strip=True)
                    subject_elem = cols[1]
                    remarks = cols[2].get_text(strip=True)
                    
                    # Extract subject text and PDF link
                    subject_text = subject_elem.get_text(strip=True)
                    pdf_link = None
                    
                    # Try to find link in subject
                    link_elem = subject_elem.find('a')
                    if link_elem and link_elem.get('href'):
                        pdf_link = urljoin('https://ibbi.gov.in', link_elem['href'])
                    
                    order = {
                        'order_date': order_date,
                        'subject': subject_text,
                        'remarks': remarks,
                        'pdf_link': pdf_link
                    }
                    orders.append(order)
                    logger.info(f"Extracted order: {subject_text[:50]}...")
            
        except Exception as e:
            logger.error(f"Error parsing table: {e}")
        
        return orders
    
    def extract_pdf_data(self, pdf_url: str) -> Dict:
        """Extract detailed information from PDF"""
        pdf_data = {
            'pdf_url': pdf_url,
            'corporate_debtor': None,
            'case_number': None,
            'order_date': None,
            'bench': None,
            'ibc_status': None,
            'order_type': None,
            'resolution_professional': None,
            'financial_creditor': None,
            'operational_creditor': None,
            'full_text': None,
            'extraction_status': 'pending'
        }
        
        try:
            logger.info(f"Processing PDF: {pdf_url}")
            
            # Download PDF
            response = self.session.get(pdf_url, timeout=15)
            response.raise_for_status()
            
            # Save temporarily
            temp_pdf = 'temp_order.pdf'
            with open(temp_pdf, 'wb') as f:
                f.write(response.content)
            
            # Extract text using pdfplumber
            with pdfplumber.open(temp_pdf) as pdf:
                full_text = ""
                for page in pdf.pages:
                    full_text += page.extract_text() + "\n"
            
            # Parse extracted text for key information
            pdf_data['full_text'] = full_text
            pdf_data['corporate_debtor'] = self._extract_corporate_debtor(full_text)
            pdf_data['case_number'] = self._extract_case_number(full_text)
            pdf_data['order_date'] = self._extract_order_date(full_text)
            pdf_data['bench'] = self._extract_bench(full_text)
            pdf_data['ibc_status'] = self._extract_ibc_status(full_text)
            pdf_data['order_type'] = self._extract_order_type(full_text)
            pdf_data['resolution_professional'] = self._extract_resolution_professional(full_text)
            pdf_data['financial_creditor'] = self._extract_financial_creditor(full_text)
            pdf_data['operational_creditor'] = self._extract_operational_creditor(full_text)
            
            pdf_data['extraction_status'] = 'success'
            logger.info(f"Successfully extracted PDF data for: {pdf_data['corporate_debtor']}")
            
            # Clean up temp file
            if os.path.exists(temp_pdf):
                os.remove(temp_pdf)
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_url}: {e}")
            pdf_data['extraction_status'] = f'error: {str(e)}'
        
        return pdf_data
    
    def _extract_corporate_debtor(self, text: str) -> Optional[str]:
        """Extract corporate debtor name"""
        patterns = [
            r'In\s+the\s+matter\s+of\s+([^[(\n]+)',
            r'Corporate\s+Debtor[:\s]*([^(\n]+)',
            r'\bCD\s*:\s*([^(\n]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_case_number(self, text: str) -> Optional[str]:
        """Extract case/petition number"""
        patterns = [
            r'CP\s*\(\s*IB\s*\)\s*(?:No\.?)?\s*([\d/\-A-Za-z]+)',
            r'Case\s+No\.?\s*:?\s*([\d/\-A-Za-z]+)',
            r'\[CP\s*\(\s*IB\s*\)\s+([^\]]+)\]'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_order_date(self, text: str) -> Optional[str]:
        """Extract order date"""
        patterns = [
            r'(\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})',
            r'(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{4})',
            r'Dated\s+the\s+(\d+.*?\d{4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_bench(self, text: str) -> Optional[str]:
        """Extract NCLT bench name"""
        patterns = [
            r'NCLT\s+(?:Bench|at|New Delhi|Mumbai|Chennai|Bengaluru|Ahmedabad|Delhi|Chandigarh|Guwahati|Indore|Jaipur|Kolkata)\s+([^(\n]+)',
            r'(National\s+Company\s+Law\s+Tribunal[^(\n]*)',
            r'Bench\s*:?\s*([^(\n]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                val = match.group(1).strip()
                if val and len(val) < 100:
                    return val
        return None
    
    def _extract_ibc_status(self, text: str) -> Optional[str]:
        """Extract IBC status/stage"""
        if re.search(r'Resolution Plan.*Approved', text, re.IGNORECASE):
            return 'Resolution Plan Approved'
        elif re.search(r'Admission.*Final Order', text, re.IGNORECASE):
            return 'Admitted'
        elif re.search(r'Liquidation', text, re.IGNORECASE):
            return 'Liquidation'
        elif re.search(r'Pre-pack', text, re.IGNORECASE):
            return 'Pre-pack Insolvency'
        elif re.search(r'Fast-track', text, re.IGNORECASE):
            return 'Fast-track Insolvency'
        return None
    
    def _extract_order_type(self, text: str) -> Optional[str]:
        """Extract order type"""
        keywords = [
            'Resolution Plan Approved',
            'Admission - Final Order',
            'Admission',
            'Liquidation Order',
            'Appointment of Liquidator',
            'Appointment of Resolution Professional',
            'Moratorium',
            'Adjournment'
        ]
        
        for keyword in keywords:
            if keyword.lower() in text.lower():
                return keyword
        return None
    
    def _extract_resolution_professional(self, text: str) -> Optional[str]:
        """Extract Resolution Professional name"""
        patterns = [
            r'Resolution\s+Professional\s*:?\s*([^\n(]+)',
            r'RP\s*:?\s*([^\n(]+)',
            r'Insolvency\s+Professional\s*:?\s*([^\n(]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                val = match.group(1).strip()
                if val and len(val) < 100 and len(val) > 2:
                    return val
        return None
    
    def _extract_financial_creditor(self, text: str) -> Optional[str]:
        """Extract Financial Creditor"""
        patterns = [
            r'Financial\s+Creditor\s*:?\s*([^\n(]+)',
            r'Bank\s*:?\s*([^\n(]+)',
            r'Lender\s*:?\s*([^\n(]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                val = match.group(1).strip()
                if val and len(val) < 150:
                    return val
        return None
    
    def _extract_operational_creditor(self, text: str) -> Optional[str]:
        """Extract Operational Creditor"""
        patterns = [
            r'Operational\s+Creditor\s*:?\s*([^\n(]+)',
            r'Applicant\s*:?\s*([^\n(]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                val = match.group(1).strip()
                if val and len(val) < 150:
                    return val
        return None
    
    def scrape_all_pages(self, max_pages: int = 5) -> List[Dict]:
        """Scrape all pages and extract order data"""
        logger.info(f"Starting to scrape up to {max_pages} pages")
        
        for page_num in range(1, max_pages + 1):
            soup = self.fetch_page(page_num)
            
            if not soup:
                logger.warning(f"Failed to fetch page {page_num}, stopping")
                break
            
            page_orders = self.extract_order_data(soup)
            
            if not page_orders:
                logger.info(f"No orders found on page {page_num}, stopping")
                break
            
            self.orders_data.extend(page_orders)
            time.sleep(1)  # Be respectful to the server
        
        logger.info(f"Total orders extracted: {len(self.orders_data)}")
        return self.orders_data
    
    def process_pdfs(self, max_pdfs: Optional[int] = None) -> List[Dict]:
        """Process PDFs for orders that have them"""
        pdfs_to_process = self.orders_data.copy()
        
        if max_pdfs:
            pdfs_to_process = pdfs_to_process[:max_pdfs]
        
        logger.info(f"Processing {len(pdfs_to_process)} PDFs")
        
        for i, order in enumerate(pdfs_to_process, 1):
            if order['pdf_link']:
                logger.info(f"Processing PDF {i}/{len(pdfs_to_process)}")
                pdf_info = self.extract_pdf_data(order['pdf_link'])
                
                # Merge with order data
                merged_data = {**order, **pdf_info}
                self.pdf_data.append(merged_data)
                
                time.sleep(2)  # Be respectful to the server
            else:
                logger.warning(f"No PDF link found for: {order['subject']}")
        
        logger.info(f"Total PDFs processed: {len(self.pdf_data)}")
        return self.pdf_data
    
    def save_to_csv(self, filename: str = 'ibbi_orders.csv'):
        """Save orders data to CSV"""
        if not self.orders_data:
            logger.warning("No orders data to save")
            return
        
        df = pd.DataFrame(self.orders_data)
        df.to_csv(filename, index=False, encoding='utf-8')
        logger.info(f"Orders saved to {filename}")
    
    def save_pdf_data_to_csv(self, filename: str = 'ibbi_pdf_data.csv'):
        """Save PDF extracted data to CSV"""
        if not self.pdf_data:
            logger.warning("No PDF data to save")
            return
        
        # Select relevant columns for output
        df = pd.DataFrame(self.pdf_data)
        
        # Reorder columns for better readability
        cols = ['order_date', 'corporate_debtor', 'case_number', 'order_type', 
                'ibc_status', 'remarks', 'resolution_professional', 'bench',
                'pdf_url', 'extraction_status']
        
        # Only include columns that exist
        cols = [col for col in cols if col in df.columns]
        df = df[cols]
        
        df.to_csv(filename, index=False, encoding='utf-8')
        logger.info(f"PDF data saved to {filename}")
    
    def save_to_excel(self, filename: str = 'ibbi_orders.xlsx'):
        """Save both orders and PDF data to Excel with multiple sheets"""
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            if self.orders_data:
                df_orders = pd.DataFrame(self.orders_data)
                df_orders.to_excel(writer, sheet_name='Orders Summary', index=False)
                logger.info("Orders summary sheet created")
            
            if self.pdf_data:
                df_pdf = pd.DataFrame(self.pdf_data)
                
                # Select relevant columns
                cols = ['order_date', 'corporate_debtor', 'case_number', 'order_type', 
                        'ibc_status', 'remarks', 'resolution_professional', 'bench',
                        'financial_creditor', 'operational_creditor', 'extraction_status']
                cols = [col for col in cols if col in df_pdf.columns]
                
                df_pdf_selected = df_pdf[cols]
                df_pdf_selected.to_excel(writer, sheet_name='PDF Data', index=False)
                logger.info("PDF data sheet created")
        
        logger.info(f"Data saved to {filename}")


def main(argv=None):
    """Command-line entry point."""
    import argparse
    ap = argparse.ArgumentParser(description="Scrape NCLT orders from ibbi.gov.in and pull key fields out of the order PDFs.")
    ap.add_argument("--pages", type=int, default=5, help="listing pages to read (default 5)")
    ap.add_argument("--pdfs", type=int, default=10, help="order PDFs to download and parse; 0 skips PDFs (default 10)")
    ap.add_argument("--out", default="output", help="output folder (default ./output)")
    ap.add_argument("--no-excel", action="store_true", help="skip the combined .xlsx")
    args = ap.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    scraper = IBBIScraper()
    scraper.scrape_all_pages(max_pages=args.pages)
    scraper.save_to_csv(os.path.join(args.out, "ibbi_orders.csv"))
    if args.pdfs:
        scraper.process_pdfs(max_pdfs=args.pdfs)
        scraper.save_pdf_data_to_csv(os.path.join(args.out, "ibbi_pdf_data.csv"))
    if not args.no_excel:
        scraper.save_to_excel(os.path.join(args.out, "ibbi_orders_complete.xlsx"))
    print(f"orders: {len(scraper.orders_data)}  pdfs parsed: {len(scraper.pdf_data)}  ->  {args.out}/")


if __name__ == "__main__":
    main()
