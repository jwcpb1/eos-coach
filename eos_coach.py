#!/usr/bin/env python3
"""
EOS Coach - Retrieval Augmented Generation Application
A coaching assistant based on the Traction book by Gino Wickman
"""

import os
import streamlit as st
import chromadb
from pathlib import Path
import re
from typing import List, Dict, Any
from dataclasses import dataclass
import openai
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

@dataclass
class ChapterContent:
    """Data class to hold chapter information"""
    chapter_num: int
    title: str
    content: str
    page_range: str
    file_path: str

class EOSDocumentLoader:
    """Loads and processes EOS chapter documents"""
    
    def __init__(self, chapters_dir: str = "chapters"):
        self.chapters_dir = Path(chapters_dir)
        self.chapters = []
        
    def load_chapters(self) -> List[ChapterContent]:
        """Load all chapter files from the chapters directory"""
        chapter_files = list(self.chapters_dir.glob("Chapter_*.txt"))
        
        for file_path in sorted(chapter_files):
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                
                # Extract chapter info from filename
                filename = file_path.stem
                match = re.search(r'Chapter_(\d+)_(.+)_pages_(\d+-\d+)', filename)
                
                if match:
                    chapter_num = int(match.group(1))
                    title = match.group(2).replace('_', ' ')
                    page_range = match.group(3)
                    
                    chapter = ChapterContent(
                        chapter_num=chapter_num,
                        title=title,
                        content=content,
                        page_range=page_range,
                        file_path=str(file_path)
                    )
                    self.chapters.append(chapter)
                    
            except Exception as e:
                st.error(f"Error loading {file_path}: {str(e)}")
                
        return sorted(self.chapters, key=lambda x: x.chapter_num)

class EOSVectorStore:
    """Manages the vector database for EOS content"""
    
    def __init__(self, collection_name: str = "eos_chapters"):
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.collection_name = collection_name
        self.collection = None
        
    def create_collection(self):
        """Create or get the collection"""
        try:
            self.collection = self.client.get_collection(name=self.collection_name)
            st.info("Using existing collection")
        except:
            self.collection = self.client.create_collection(name=self.collection_name)
            st.info("Created new collection")
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence boundaries
            if end < len(text):
                last_period = chunk.rfind('.')
                last_newline = chunk.rfind('\n')
                break_point = max(last_period, last_newline)
                
                if break_point > start + chunk_size // 2:
                    chunk = text[start:break_point + 1]
                    end = break_point + 1
            
            chunks.append(chunk.strip())
            start = end - overlap
            
        return chunks
    
    def add_chapters(self, chapters: List[ChapterContent]):
        """Add chapters to the vector store"""
        if not self.collection:
            self.create_collection()
            
        documents = []
        metadatas = []
        ids = []
        
        for chapter in chapters:
            chunks = self.chunk_text(chapter.content)
            
            for i, chunk in enumerate(chunks):
                doc_id = f"chapter_{chapter.chapter_num}_chunk_{i}"
                
                documents.append(chunk)
                metadatas.append({
                    "chapter_num": chapter.chapter_num,
                    "chapter_title": chapter.title,
                    "page_range": chapter.page_range,
                    "chunk_index": i,
                    "file_path": chapter.file_path
                })
                ids.append(doc_id)
        
        # Add to collection in batches
        batch_size = 100
        for i in range(0, len(documents), batch_size):
            batch_docs = documents[i:i+batch_size]
            batch_metas = metadatas[i:i+batch_size]
            batch_ids = ids[i:i+batch_size]
            
            self.collection.add(
                documents=batch_docs,
                metadatas=batch_metas,
                ids=batch_ids
            )
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant content"""
        if not self.collection:
            return []
            
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        return [
            {
                "content": doc,
                "metadata": meta,
                "distance": dist
            }
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0], 
                results["distances"][0]
            )
        ]

class EOSCoach:
    """Main EOS coaching assistant"""
    
    def __init__(self):
        self.vector_store = EOSVectorStore()
        self.openai_client = None
        self.initialize_openai()
        
    def initialize_openai(self):
        """Initialize OpenAI client"""
        try:
            api_key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY", None)
            # Check if it's a real API key (not the placeholder)
            if api_key and api_key != "your-real-openai-key" and api_key.startswith("sk-"):
                self.openai_client = OpenAI(api_key=api_key)
                print("✅ OpenAI API key loaded successfully")
            else:
                self.openai_client = None
                print("⚠️ No valid OpenAI API key found")
        except Exception as e:
            # Handle case where secrets.toml doesn't exist or is malformed
            self.openai_client = None
            print(f"❌ Error loading OpenAI API key: {e}")
    
    def setup_knowledge_base(self, force_rebuild: bool = False):
        """Set up the knowledge base from chapter files"""
        loader = EOSDocumentLoader()
        chapters = loader.load_chapters()
        
        if not chapters:
            st.error("No chapter files found! Please ensure chapters are in the 'chapters' directory.")
            return False
        
        st.info(f"Found {len(chapters)} chapters")
        
        # Check if collection already exists
        try:
            collection = self.vector_store.client.get_collection(name=self.vector_store.collection_name)
            if not force_rebuild:
                self.vector_store.collection = collection
                st.success("Knowledge base already exists and loaded!")
                return True
        except:
            pass
        
        # Build the knowledge base
        with st.spinner("Building knowledge base..."):
            self.vector_store.add_chapters(chapters)
        
        st.success("Knowledge base created successfully!")
        return True
    
    def get_context(self, query: str, n_results: int = 3) -> str:
        """Retrieve relevant context for the query"""
        search_results = self.vector_store.search(query, n_results)
        
        if not search_results:
            return "No relevant context found."
        
        context_parts = []
        for result in search_results:
            chapter_info = f"Chapter {result['metadata']['chapter_num']}: {result['metadata']['chapter_title']}"
            content = result['content']
            context_parts.append(f"From {chapter_info}:\n{content}")
        
        return "\n\n---\n\n".join(context_parts)
    
    def generate_response(self, query: str, context: str) -> str:
        """Generate a coaching response using OpenAI"""
        if not self.openai_client:
            return "OpenAI API key not configured. Please set your API key to get AI-powered responses."
        
        system_prompt = """You are an expert EOS (Entrepreneurial Operating System) coach based on Gino Wickman's book "Traction". 
        You help entrepreneurs implement EOS in their businesses. 

        Use the provided context from the Traction book to give specific, actionable advice. 
        Always reference which chapter or concept you're drawing from.
        Be encouraging but direct, just like Gino Wickman's writing style.
        Focus on practical implementation and real-world application.

        If the question is outside the scope of EOS/Traction, politely redirect to EOS concepts that might be relevant."""
        
        user_prompt = f"""Based on this context from the Traction book:

{context}

Please answer this entrepreneur's question: {query}

Provide specific, actionable advice based on the EOS methodology."""

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def coach(self, query: str) -> Dict[str, Any]:
        """Main coaching function"""
        # Get relevant context
        context = self.get_context(query)
        
        # Generate response
        response = self.generate_response(query, context)
        
        return {
            "response": response,
            "context": context,
            "sources": self.vector_store.search(query, 3)
        }

def main():
    """Main Streamlit application"""
    st.set_page_config(
        page_title="EOS Coach",
        page_icon="🎯",
        layout="wide"
    )
    
    st.title("🎯 EOS Coach")
    st.subheader("Your AI Assistant for Implementing the Entrepreneurial Operating System")
    
    # Initialize coach
    if 'coach' not in st.session_state:
        st.session_state.coach = EOSCoach()
    
    # Sidebar for setup
    with st.sidebar:
        st.header("⚙️ Setup")
        
        if st.button("🔄 Rebuild Knowledge Base"):
            with st.spinner("Rebuilding knowledge base..."):
                success = st.session_state.coach.setup_knowledge_base(force_rebuild=True)
                if success:
                    st.success("Knowledge base rebuilt!")
        
        if st.button("📚 Load Knowledge Base"):
            success = st.session_state.coach.setup_knowledge_base(force_rebuild=False)
        
        st.markdown("---")
        st.header("📖 About EOS")
        st.markdown("""
        The Entrepreneurial Operating System (EOS) is a complete system of tools, concepts and philosophies that helps entrepreneurs get what they want from their businesses.
        
        **The Six Key Components:**
        - 🎯 Vision
        - 👥 People  
        - 📊 Data
        - ❗ Issues
        - ⚙️ Process
        - 🎯 Traction
        """)
    
    # Main interface
    st.markdown("## Ask Your EOS Question")
    
    # Sample questions
    with st.expander("💡 Sample Questions"):
        st.markdown("""
        - How do I start implementing EOS in my company?
        - What is the Accountability Chart and how do I create one?
        - How do I run effective Level 10 meetings?
        - What are Rocks and how do I set them?
        - How do I identify my company's Core Values?
        - What is the Vision/Traction Organizer?
        - How do I solve issues using IDS?
        - What does it mean to have the right people in the right seats?
        """)
    
    # Chat interface
    query = st.text_area(
        "What EOS challenge can I help you with?",
        placeholder="e.g., How do I get my leadership team aligned on our vision?",
        height=100
    )
    
    if st.button("🚀 Get Coaching", type="primary"):
        if not query.strip():
            st.warning("Please enter a question!")
        else:
            with st.spinner("Thinking..."):
                result = st.session_state.coach.coach(query)
            
            # Display response
            st.markdown("## 💬 EOS Coach Response")
            st.markdown(result["response"])
            
            # Show sources in an expander
            with st.expander("📚 Sources from Traction Book"):
                for i, source in enumerate(result["sources"]):
                    st.markdown(f"""
                    **Source {i+1}:** Chapter {source['metadata']['chapter_num']} - {source['metadata']['chapter_title']} 
                    (Pages {source['metadata']['page_range']})
                    
                    {source['content'][:300]}...
                    """)
    
    # Chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Footer
    st.markdown("---")
    st.markdown("*Based on 'Traction: Get a Grip on Your Business' by Gino Wickman*")

if __name__ == "__main__":
    main()
