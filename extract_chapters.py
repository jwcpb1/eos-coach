#!/usr/bin/env python3
"""
Extract individual chapters from Traction PDF
"""

import os
import subprocess
from pathlib import Path

def extract_chapter(chapter_num, start_page, end_page, chapter_title):
    """Extract a specific chapter and save it to a labeled file"""
    
    pdf_path = "/home/jwcpb1/traction_project/traction.pdf"
    output_dir = Path("/home/jwcpb1/traction_project/chapters")
    output_dir.mkdir(exist_ok=True)
    
    # Create filename
    filename = f"Chapter_{chapter_num:02d}_{chapter_title.replace(' ', '_').replace(':', '').replace('?', '').replace('!', '')}.txt"
    output_file = output_dir / filename
    
    print(f"Extracting Chapter {chapter_num}: {chapter_title}")
    print(f"  Pages: {start_page}-{end_page}")
    print(f"  Output: {filename}")
    
    # Use the OCR extraction
    command = [
        '/home/jwcpb1/.venv/bin/python', 
        '/home/jwcpb1/traction_project/pdf_text_extractor.py',
        pdf_path,
        '--pages', f'{start_page}-{end_page}',
        '--method', 'ocr'
    ]
    
    try:
        # Run extraction
        result = subprocess.run(command, capture_output=True, text=True, cwd="/home/jwcpb1/traction_project")
        
        if result.returncode == 0:
            # Find the extracted file
            temp_file = f"/home/jwcpb1/traction_project/extracted_text/extracted_text_ocr_pages_{start_page}-{end_page}.txt"
            
            if os.path.exists(temp_file):
                # Read the content and add header
                with open(temp_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Create formatted content with header
                formatted_content = f"""TRACTION - CHAPTER {chapter_num}
{chapter_title}
Pages {start_page}-{end_page}
{'='*80}

{content}"""
                
                # Save to chapter file
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(formatted_content)
                
                print(f"  ✅ Successfully extracted to: {output_file}")
                
                # Clean up temp file
                os.remove(temp_file)
                
            else:
                print(f"  ❌ Temp file not found: {temp_file}")
        else:
            print(f"  ❌ Extraction failed: {result.stderr}")
            
    except Exception as e:
        print(f"  ❌ Error: {e}")

def main():
    """Extract chapters 3-9 based on estimated page ranges"""
    
    print("EXTRACTING TRACTION CHAPTERS 3-9")
    print("=" * 50)
    
    # I'll need to estimate chapter boundaries - let me extract some sample pages first
    # to find exact chapter starts
    
    chapters = [
        # (chapter_num, start_page, end_page, title)
        (3, 35, 65, "The Vision Component - Do They See What You Are Saying?"),
        (4, 66, 95, "The People Component - Surround Yourself with Good People"),
        (5, 96, 125, "The Data Component - Safety in Numbers"),
        (6, 126, 155, "The Issues Component - Decide!"),
        (7, 156, 185, "The Process Component - Finding Your Way"),
        (8, 186, 215, "The Traction Component - From Luftmensch to Action!"),
        (9, 216, 235, "Pulling It All Together - The Grand Journey"),
    ]
    
    print("Note: Page ranges are estimated. Let me first check some chapter boundaries...")
    
    # First, let's sample some pages to find exact chapter starts
    sample_pages = [30, 35, 40, 60, 65, 70, 90, 95, 100, 120, 125, 130, 150, 155, 160, 180, 185, 190, 210, 215, 220]
    
    for page in sample_pages[:5]:  # Check first few sample pages
        print(f"\nChecking page {page} for chapter boundaries...")
        command = [
            '/home/jwcpb1/.venv/bin/python', 
            '/home/jwcpb1/traction_project/pdf_text_extractor.py',
            '/home/jwcpb1/traction_project/traction.pdf',
            '--pages', f'{page}-{page}',
            '--method', 'ocr'
        ]
        
        try:
            result = subprocess.run(command, capture_output=True, text=True, cwd="/home/jwcpb1/traction_project")
            if result.returncode == 0:
                temp_file = f"/home/jwcpb1/traction_project/extracted_text/extracted_text_ocr_pages_{page}-{page}.txt"
                if os.path.exists(temp_file):
                    with open(temp_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Look for chapter headers
                    lines = content.split('\n')
                    for line in lines[:10]:  # Check first 10 lines
                        if 'CHAPTER' in line.upper() or 'THE ' in line and 'COMPONENT' in line.upper():
                            print(f"  Found: {line.strip()}")
                    
                    os.remove(temp_file)
        except:
            pass

if __name__ == "__main__":
    main()