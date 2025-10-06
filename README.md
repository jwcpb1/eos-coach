# 🎯 EOS Coach - AI-Powered Business Coaching Assistant

An intelligent Retrieval Augmented Generation (RAG) application that provides personalized business coaching based on Gino Wickman's "Traction: Get a Grip on Your Business" and the Entrepreneurial Operating System (EOS) methodology.

## 🌟 Features

- **AI-Powered Coaching**: Get personalized advice based on the complete Traction book content
- **Semantic Search**: Find relevant EOS concepts and guidance using vector similarity search
- **Source Attribution**: See exactly which chapters and pages your advice comes from
- **Interactive Web Interface**: Clean, professional Streamlit-based UI
- **Complete Knowledge Base**: All 10 chapters of Traction processed and searchable

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **AI/LLM**: OpenAI GPT-3.5-turbo
- **Vector Database**: ChromaDB
- **Framework**: LangChain
- **Language**: Python 3.11+

## 📚 Knowledge Base

The application includes content from all major chapters of Traction:

1. **The Entrepreneurial Operating System** (pages 16-26)
2. **Letting Go** (pages 27-38)
3. **Vision Component** (pages 39-88)
4. **People Component** (pages 89-121)
5. **Data Component** (pages 122-135)
6. **Issues Component** (pages 136-152)
7. **Process Component** (pages 153-167)
8. **Traction Component** (pages 168-202)
9. **Pulling It All Together** (pages 203-220)
10. **Getting Started** (pages 221-228)

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- OpenAI API key
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd eos-coach
   ```

2. **Set up virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install streamlit chromadb openai langchain python-dotenv
   ```

4. **Configure OpenAI API Key**
   
   Create a `.env` file in the project root:
   ```env
   OPENAI_API_KEY=your-openai-api-key-here
   ```
   
   Or create `.streamlit/secrets.toml`:
   ```toml
   OPENAI_API_KEY = "your-openai-api-key-here"
   ```

5. **Run the application**
   ```bash
   streamlit run eos_coach.py
   ```

6. **Access the application**
   
   Open your browser and go to `http://localhost:8501`

### First Time Setup

1. Click "📚 Load Knowledge Base" in the sidebar to process all chapter content
2. Wait for the "Knowledge base created successfully!" message
3. Start asking EOS-related questions!

## 💡 Sample Questions

Try asking the EOS Coach:

- "How do I implement the Accountability Chart in my organization?"
- "What's the difference between Vision and Traction Components?"
- "How do I run effective Level 10 meetings?"
- "What are Rocks and how do I set quarterly priorities?"
- "How do I know if I have the right people in the right seats?"
- "What should I focus on first when implementing EOS?"

## 🏗️ Architecture

### Core Components

- **`EOSDocumentLoader`**: Processes and loads chapter content from text files
- **`EOSVectorStore`**: Manages ChromaDB vector database for semantic search
- **`EOSCoach`**: Main coaching logic with OpenAI integration
- **Streamlit UI**: Professional web interface with sidebar controls

### Data Flow

1. **Document Loading**: Chapter text files are processed and chunked
2. **Embedding Creation**: Text chunks are converted to vector embeddings
3. **Query Processing**: User questions are embedded and matched against knowledge base
4. **Context Retrieval**: Relevant content is retrieved based on similarity
5. **AI Response**: OpenAI generates personalized coaching advice
6. **Source Attribution**: Shows which chapters/pages the advice comes from

## 📁 Project Structure

```
eos-coach/
├── eos_coach.py              # Main application
├── chapters/                 # Chapter text files (10 chapters)
├── .env                     # Environment variables (not in git)
├── .streamlit/
│   └── secrets.toml         # Streamlit secrets (not in git)
├── .gitignore               # Git ignore file
├── README.md                # This file
└── requirements.txt         # Python dependencies
```

## 🔧 Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key for GPT-3.5-turbo access

### Application Settings

- **Port**: Default Streamlit port (8501)
- **Model**: GPT-3.5-turbo for cost-effective responses
- **Chunk Size**: 1000 characters with 200 character overlap
- **Search Results**: Top 3 most relevant chunks per query

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is for educational and business development purposes. The Traction book content is copyrighted by Gino Wickman.

## 🙏 Acknowledgments

- **Gino Wickman** for the EOS methodology and Traction book
- **OpenAI** for GPT-3.5-turbo language model
- **ChromaDB** for vector database capabilities
- **Streamlit** for the web application framework

## 📞 Support

For support or questions about EOS implementation, consult with certified EOS implementers or visit the official EOS website.

---

**Built with ❤️ for entrepreneurs ready to get traction in their business!** 🎯