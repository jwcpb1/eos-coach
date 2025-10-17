#!/bin/bash

echo "🚀 Preparing EOS Coach for deployment..."

# Check if required files exist
echo "📋 Checking required files..."

if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt missing!"
    exit 1
fi

if [ ! -f "eos_coach.py" ]; then
    echo "❌ eos_coach.py missing!"
    exit 1
fi

if [ ! -d "chapters" ]; then
    echo "❌ chapters/ directory missing!"
    exit 1
fi

echo "✅ Core files present"

# Check if .streamlit directory exists
if [ ! -d ".streamlit" ]; then
    echo "📁 Creating .streamlit directory..."
    mkdir .streamlit
fi

# Create config.toml if it doesn't exist
if [ ! -f ".streamlit/config.toml" ]; then
    echo "⚙️ Creating Streamlit config..."
    cat > .streamlit/config.toml << EOF
[theme]
primaryColor = "#ff4b4b"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"

[server]
headless = true
port = 8501
enableCORS = false
EOF
fi

# Create secrets example if it doesn't exist
if [ ! -f ".streamlit/secrets.example.toml" ]; then
    echo "🔑 Creating secrets example..."
    cat > .streamlit/secrets.example.toml << EOF
# Streamlit Secrets (for API keys)
# Copy this to .streamlit/secrets.toml and add your actual API key

OPENAI_API_KEY = "your-openai-api-key-here"
EOF
fi

# Update .gitignore
echo "🚫 Updating .gitignore..."
cat > .gitignore << EOF
# Environment files
.env
.streamlit/secrets.toml

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# ChromaDB (keep the structure but not the data for deployment)
chroma_db/*.bin
chroma_db/*.json
EOF

echo "📊 Checking file sizes..."
du -sh chapters/ chroma_db/ 2>/dev/null || echo "Some directories may not exist yet"

echo ""
echo "🎉 Deployment preparation complete!"
echo ""
echo "📋 Next steps for Streamlit Cloud deployment:"
echo "1. Push your code to GitHub"
echo "2. Go to https://share.streamlit.io"
echo "3. Connect your GitHub repository"
echo "4. Add your OpenAI API key in Streamlit Cloud secrets"
echo "5. Deploy!"
echo ""
echo "🔑 Don't forget to add your OpenAI API key to Streamlit Cloud secrets:"
echo "   OPENAI_API_KEY = \"your-actual-api-key\""