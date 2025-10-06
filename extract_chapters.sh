#!/bin/bash
# Extract chapters from Traction PDF in manageable chunks

echo "🚀 Extracting Traction Chapters 3-9..."
echo "============================================"

# Create chapters directory
mkdir -p /home/jwcpb1/traction_project/chapters

cd /home/jwcpb1/traction_project

# Chapter 3 (39-88) - split into 2 parts
echo "📖 Extracting Chapter 3 Part 1 (pages 39-63)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "39-63" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_39-63.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_39-63.txt" "chapters/Chapter_03_Part1_pages_39-63.txt"
    echo "   ✅ Chapter 3 Part 1 extracted"
fi

echo "📖 Extracting Chapter 3 Part 2 (pages 64-88)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "64-88" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_64-88.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_64-88.txt" "chapters/Chapter_03_Part2_pages_64-88.txt"
    echo "   ✅ Chapter 3 Part 2 extracted"
fi

# Chapter 4 (89-121)
echo "📖 Extracting Chapter 4 (pages 89-121)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "89-121" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_89-121.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_89-121.txt" "chapters/Chapter_04_pages_89-121.txt"
    echo "   ✅ Chapter 4 extracted"
fi

# Chapter 5 (122-135)
echo "📖 Extracting Chapter 5 (pages 122-135)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "122-135" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_122-135.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_122-135.txt" "chapters/Chapter_05_pages_122-135.txt"
    echo "   ✅ Chapter 5 extracted"
fi

# Chapter 6 (136-152)
echo "📖 Extracting Chapter 6 (pages 136-152)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "136-152" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_136-152.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_136-152.txt" "chapters/Chapter_06_pages_136-152.txt"
    echo "   ✅ Chapter 6 extracted"
fi

# Chapter 7 (153-167)
echo "📖 Extracting Chapter 7 (pages 153-167)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "153-167" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_153-167.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_153-167.txt" "chapters/Chapter_07_pages_153-167.txt"
    echo "   ✅ Chapter 7 extracted"
fi

# Chapter 8 (168-202) - split into 2 parts
echo "📖 Extracting Chapter 8 Part 1 (pages 168-185)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "168-185" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_168-185.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_168-185.txt" "chapters/Chapter_08_Part1_pages_168-185.txt"
    echo "   ✅ Chapter 8 Part 1 extracted"
fi

echo "📖 Extracting Chapter 8 Part 2 (pages 186-202)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "186-202" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_186-202.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_186-202.txt" "chapters/Chapter_08_Part2_pages_186-202.txt"
    echo "   ✅ Chapter 8 Part 2 extracted"
fi

# Chapter 9 (203-220)
echo "📖 Extracting Chapter 9 (pages 203-220)..."
/home/jwcpb1/.venv/bin/python pdf_text_extractor.py traction.pdf --pages "203-220" --method ocr
if [ -f "extracted_text/extracted_text_ocr_pages_203-220.txt" ]; then
    cp "extracted_text/extracted_text_ocr_pages_203-220.txt" "chapters/Chapter_09_pages_203-220.txt"
    echo "   ✅ Chapter 9 extracted"
fi

echo ""
echo "🎉 Chapter extraction complete!"
echo "📁 Check the chapters/ directory for all extracted files"
echo ""

# List extracted files
echo "📚 Extracted chapters:"
ls -la chapters/