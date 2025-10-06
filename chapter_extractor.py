#!/usr/bin/env python3
"""
Extract specific chapters from Traction PDF
"""

import os
import subprocess
from pathlib import Path

def extract_chapters():
    """Extract chapters 3-9 from Traction PDF"""
    
    # Chapter page ranges as provided by user
    chapters = {
        3: (39, 88),
        4: (89, 121), 
        5: (122, 135),
        6: (136, 152),
        7: (153, 167),
        8: (168, 202),
        9: (203, 220)
    }
    
    pdf_path = "/home/jwcpb1/traction_project/traction.pdf"
    extractor_script = "/home/jwcpb1/traction_project/pdf_text_extractor.py"
    python_path = "/home/jwcpb1/.venv/bin/python"
    
    # Create chapters directory
    chapters_dir = Path("/home/jwcpb1/traction_project/chapters")
    chapters_dir.mkdir(exist_ok=True)
    
    print("🚀 Starting chapter extraction...")
    print("=" * 60)
    
    for chapter_num, (start_page, end_page) in chapters.items():
        print(f"\n📖 Extracting Chapter {chapter_num} (pages {start_page}-{end_page})...")
        
        # Run extraction command
        cmd = [
            python_path,
            extractor_script,
            pdf_path,
            "--pages", f"{start_page}-{end_page}",
            "--method", "ocr"
        ]
        
        try:
            # Run the extraction
            result = subprocess.run(cmd, capture_output=True, text=True, cwd="/home/jwcpb1/traction_project")
            
            if result.returncode == 0:
                # Move the generated file to our chapters directory with a better name
                source_file = f"/home/jwcpb1/traction_project/extracted_text/extracted_text_ocr_pages_{start_page}-{end_page}.txt"
                target_file = chapters_dir / f"Chapter_{chapter_num:02d}_pages_{start_page}-{end_page}.txt"
                
                if os.path.exists(source_file):
                    # Copy and rename the file
                    os.system(f'cp "{source_file}" "{target_file}"')
                    
                    # Get file stats
                    with open(target_file, 'r') as f:
                        content = f.read()
                        words = len(content.split())
                        pages = end_page - start_page + 1
                    
                    print(f"   ✅ Success! Saved to: {target_file.name}")
                    print(f"   📊 {pages} pages, {words:,} words")
                else:
                    print(f"   ❌ Error: Source file not found at {source_file}")
            else:
                print(f"   ❌ Extraction failed for Chapter {chapter_num}")
                print(f"   Error: {result.stderr}")
                
        except Exception as e:
            print(f"   ❌ Exception during Chapter {chapter_num} extraction: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Chapter extraction complete!")
    print(f"📁 All chapters saved to: {chapters_dir}")
    
    # List all extracted files
    chapter_files = list(chapters_dir.glob("Chapter_*.txt"))
    if chapter_files:
        print(f"\n📚 Extracted {len(chapter_files)} chapters:")
        for file in sorted(chapter_files):
            size_kb = file.stat().st_size // 1024
            print(f"   📄 {file.name} ({size_kb} KB)")
    
if __name__ == "__main__":
    extract_chapters()