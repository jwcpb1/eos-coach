#!/usr/bin/env python3
"""
PDF Text Extraction Tool
Extracts text from PDFs using multiple methods to handle various PDF types
"""

import os
import sys
from pdf2image import convert_from_path
import pytesseract
import pdfplumber
import PyPDF2
from pathlib import Path
import argparse
from typing import List, Optional

class PDFTextExtractor:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.output_dir = Path(pdf_path).parent / "extracted_text"
        self.output_dir.mkdir(exist_ok=True)
    
    def method1_direct_extraction(self, page_range: Optional[tuple] = None) -> str:
        """Extract text directly from PDF (works for text-based PDFs)"""
        print("Method 1: Direct text extraction...")
        text_content = []
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                start_page = page_range[0] - 1 if page_range else 0
                end_page = page_range[1] if page_range else len(pdf.pages)
                
                for i in range(start_page, min(end_page, len(pdf.pages))):
                    page = pdf.pages[i]
                    text = page.extract_text()
                    if text:
                        text_content.append(f"=== PAGE {i+1} ===\n{text}\n")
                    else:
                        text_content.append(f"=== PAGE {i+1} ===\n[No extractable text]\n")
            
            return "\n".join(text_content)
        except Exception as e:
            return f"Error in direct extraction: {e}"
    
    def method2_ocr_extraction(self, page_range: Optional[tuple] = None) -> str:
        """Convert PDF to images and use OCR (works for scanned PDFs)"""
        print("Method 2: OCR extraction (this may take a while)...")
        text_content = []
        
        try:
            # Convert PDF to images
            if page_range:
                images = convert_from_path(
                    self.pdf_path, 
                    first_page=page_range[0], 
                    last_page=page_range[1],
                    dpi=200  # Higher DPI for better OCR
                )
                start_page = page_range[0]
            else:
                images = convert_from_path(self.pdf_path, dpi=200)
                start_page = 1
            
            for i, image in enumerate(images):
                page_num = start_page + i
                print(f"  Processing page {page_num}...")
                
                # Use OCR to extract text
                text = pytesseract.image_to_string(image, lang='eng')
                text_content.append(f"=== PAGE {page_num} ===\n{text}\n")
            
            return "\n".join(text_content)
        except Exception as e:
            return f"Error in OCR extraction: {e}"
    
    def method3_poppler_extraction(self, page_range: Optional[tuple] = None) -> str:
        """Use poppler-utils pdftotext command"""
        print("Method 3: Poppler pdftotext extraction...")
        try:
            output_file = self.output_dir / "poppler_output.txt"
            
            # Build command
            cmd = f"pdftotext"
            if page_range:
                cmd += f" -f {page_range[0]} -l {page_range[1]}"
            cmd += f' "{self.pdf_path}" "{output_file}"'
            
            # Execute command
            result = os.system(cmd)
            if result == 0 and output_file.exists():
                return output_file.read_text(encoding='utf-8', errors='ignore')
            else:
                return "Error: pdftotext command failed"
                
        except Exception as e:
            return f"Error in poppler extraction: {e}"
    
    def extract_all_methods(self, page_range: Optional[tuple] = None, save_to_file: bool = True) -> dict:
        """Extract text using all available methods"""
        results = {}
        
        # Method 1: Direct extraction
        results['direct'] = self.method1_direct_extraction(page_range)
        
        # Method 2: OCR extraction
        results['ocr'] = self.method2_ocr_extraction(page_range)
        
        # Method 3: Poppler extraction
        results['poppler'] = self.method3_poppler_extraction(page_range)
        
        if save_to_file:
            self.save_results(results, page_range)
        
        return results
    
    def save_results(self, results: dict, page_range: Optional[tuple] = None):
        """Save extraction results to files"""
        range_suffix = f"_pages_{page_range[0]}-{page_range[1]}" if page_range else "_all_pages"
        
        for method, content in results.items():
            filename = f"extracted_text_{method}{range_suffix}.txt"
            filepath = self.output_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"Saved {method} extraction to: {filepath}")
    
    def compare_methods(self, page_range: Optional[tuple] = None) -> str:
        """Compare results from different methods"""
        results = self.extract_all_methods(page_range, save_to_file=False)
        
        comparison = "=== EXTRACTION METHOD COMPARISON ===\n\n"
        
        for method, content in results.items():
            lines = content.split('\n')
            word_count = len(content.split())
            char_count = len(content)
            
            comparison += f"{method.upper()} METHOD:\n"
            comparison += f"  - Characters: {char_count}\n"
            comparison += f"  - Words: {word_count}\n"
            comparison += f"  - Lines: {len(lines)}\n"
            comparison += f"  - First 200 chars: {content[:200]!r}\n\n"
        
        return comparison

def main():
    parser = argparse.ArgumentParser(description='Extract text from PDF using multiple methods')
    parser.add_argument('pdf_path', help='Path to the PDF file')
    parser.add_argument('--pages', help='Page range (e.g., "1-5")', default=None)
    parser.add_argument('--method', choices=['direct', 'ocr', 'poppler', 'all', 'compare'], 
                       default='all', help='Extraction method to use')
    
    args = parser.parse_args()
    
    # Parse page range
    page_range = None
    if args.pages:
        try:
            start, end = map(int, args.pages.split('-'))
            page_range = (start, end)
        except ValueError:
            print("Invalid page range format. Use format like '1-5'")
            sys.exit(1)
    
    # Create extractor
    extractor = PDFTextExtractor(args.pdf_path)
    
    if args.method == 'compare':
        print(extractor.compare_methods(page_range))
    elif args.method == 'all':
        extractor.extract_all_methods(page_range)
    else:
        # Single method
        if args.method == 'direct':
            result = extractor.method1_direct_extraction(page_range)
        elif args.method == 'ocr':
            result = extractor.method2_ocr_extraction(page_range)
        elif args.method == 'poppler':
            result = extractor.method3_poppler_extraction(page_range)
        
        print(result)

if __name__ == "__main__":
    main()