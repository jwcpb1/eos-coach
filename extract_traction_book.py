#!/usr/bin/env python3
"""
Simple script to extract the entire Traction PDF as clean text
"""

import os
import sys
from pathlib import Path

def extract_full_book():
    """Extract the entire Traction book using OCR"""
    
    pdf_path = "/home/jwcpb1/traction_project/traction.pdf"
    output_file = "/home/jwcpb1/traction_project/traction_full_text.txt"
    
    print("Extracting the entire Traction book...")
    print("This will take several minutes as it processes all 250 pages...")
    print("You can monitor progress in the terminal.")
    
    # Use the extractor script
    command = f'/home/jwcpb1/.venv/bin/python /home/jwcpb1/traction_project/pdf_text_extractor.py "{pdf_path}" --method ocr'
    
    print(f"Running: {command}")
    os.system(command)
    
    # The results will be saved to extracted_text/extracted_text_ocr_all_pages.txt
    source_file = "/home/jwcpb1/traction_project/extracted_text/extracted_text_ocr_all_pages.txt"
    
    if os.path.exists(source_file):
        # Copy to a more convenient location
        os.system(f'cp "{source_file}" "{output_file}"')
        print(f"\n✅ COMPLETE! Full text saved to: {output_file}")
        
        # Show some stats
        with open(output_file, 'r') as f:
            content = f.read()
            words = len(content.split())
            chars = len(content)
            lines = len(content.split('\n'))
            
        print(f"\n📊 EXTRACTION STATS:")
        print(f"   📄 Pages: 250")
        print(f"   📝 Characters: {chars:,}")
        print(f"   🔤 Words: {words:,}")
        print(f"   📋 Lines: {lines:,}")
        
    else:
        print("❌ Extraction failed. Check the output above for errors.")

if __name__ == "__main__":
    extract_full_book()