# EOS Coach - Business Coaching Assistant

A Retrieval Augmented Generation (RAG) application providing AI-powered business coaching based on Gino Wickman's "Traction: Get a Grip on Your Business" and the Entrepreneurial Operating System (EOS) methodology.

## 🚀 Live Demo

[Try the EOS Coach →](https://your-app-name.streamlit.app)

## ✨ Features

- **AI-Powered Coaching**: Get personalized advice based on the complete Traction book content
- **Semantic Search**: Find relevant EOS concepts using vector similarity search
- **Interactive Tools**: VTO (Vision/Traction Organizer) and Organizational Checkup
- **Source Attribution**: See exactly which chapters and pages your advice comes from
- **Clean Interface**: Professional Streamlit-based UI

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **AI/LLM**: OpenAI GPT-3.5-turbo
- **Vector Database**: ChromaDB
- **Architecture**: Custom RAG implementation
- **Language**: Python 3.11+

## 📚 Knowledge Base

Contains content from all 10 chapters of Traction:
1. The Entrepreneurial Operating System
2. Letting Go
3. Vision Component
4. People Component
5. Data Component
6. Issues Component
7. Process Component
8. Traction Component
9. Pulling It All Together
10. Getting Started

## 🏃‍♂️ Quick Start

### For Streamlit Cloud Deployment:

1. Fork this repository
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Deploy this repository
5. Add your OpenAI API key in the Streamlit Cloud secrets

### For Local Development:

```bash
# Clone the repository
git clone https://github.com/your-username/eos-coach.git
cd eos-coach

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.template .env
# Edit .env with your OpenAI API key

# Run the application
streamlit run eos_coach.py
```

## 🔑 Configuration

### Required:
- **OpenAI API Key**: Get from [OpenAI Platform](https://platform.openai.com/api-keys)

### Optional:
- Customize the knowledge base by updating files in `chapters/`
- Modify coaching prompts in `eos_coach.py`

## 📁 Project Structure

```
eos-coach/
├── eos_coach.py          # Main Streamlit application
├── requirements.txt      # Python dependencies
├── .streamlit/
│   ├── config.toml      # Streamlit configuration
│   └── secrets.example.toml # Environment variables template
├── chapters/            # EOS book content (10 chapters)
├── chroma_db/          # Vector database storage
└── README.md           # This file
```

## 🤝 Contributing

This is a prototype/MVP. Feedback and suggestions are welcome!

## 📄 License

This project is for educational and prototype purposes. The EOS methodology and Traction book content are owned by Gino Wickman and EOS Worldwide.

---

**Built with ❤️ using Streamlit and ChromaDB**