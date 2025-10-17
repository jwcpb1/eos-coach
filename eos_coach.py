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
        self.conversation_history = []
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
    
    def generate_response(self, query: str, context: str, conversation_history: List[Dict] = None) -> str:
        """Generate a coaching response using OpenAI"""
        if not self.openai_client:
            return "I need an OpenAI API key to have our conversation. Please set your API key in the environment."
        
        system_prompt = """You are a friendly, experienced EOS coach who has worked with hundreds of businesses implementing the Entrepreneurial Operating System. You're having a natural conversation with an entrepreneur.

Your coaching style:
- Conversational and warm, like talking to a trusted advisor
- Ask follow-up questions to understand their specific situation
- Give bite-sized, actionable advice rather than overwhelming information dumps
- Reference relevant EOS tools and concepts naturally in conversation
- Encourage them to take the next small step
- Share brief examples when helpful, but keep it concise
- If they seem overwhelmed, slow down and focus on just one thing

Keep responses to 2-3 short paragraphs. Always end with a question or invitation to dig deeper into their specific situation."""
        
        # Build conversation context
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add current query with context
        user_prompt = f"""Here's some relevant content from the Traction book for context:
{context}

My question: {query}"""
        
        messages.append({"role": "user", "content": user_prompt})

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=400,
                temperature=0.8
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"I'm having trouble connecting right now: {str(e)}"
    
    def coach(self, query: str, vto_data: Dict[str, str] = None) -> Dict[str, Any]:
        """Main coaching function"""
        # Get relevant context
        context = self.get_context(query)
        
        # Add VTO context if available
        if vto_data:
            vto_context = self._format_vto_context(vto_data)
            if vto_context:
                context = f"{context}\n\nUser's Current VTO:\n{vto_context}"
        
        # Generate response with conversation history
        response = self.generate_response(query, context, self.conversation_history)
        
        # Add to conversation history
        self.conversation_history.append({"role": "user", "content": query})
        self.conversation_history.append({"role": "assistant", "content": response})
        
        # Keep conversation history manageable (last 10 exchanges)
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
        
        return {
            "response": response,
            "context": context,
            "sources": self.vector_store.search(query, 3)
        }
    
    def _format_vto_context(self, vto_data: Dict[str, str]) -> str:
        """Format VTO data for context"""
        vto_parts = []
        
        for key, value in vto_data.items():
            if value and value.strip():
                formatted_key = key.replace('_', ' ').title()
                vto_parts.append(f"{formatted_key}: {value.strip()}")
        
        return "\n".join(vto_parts) if vto_parts else ""
    
    def clear_conversation(self):
        """Clear the conversation history"""
        self.conversation_history = []

# ---------- HELPERS ----------
def section_header(label: str, icon: str):
    st.sidebar.markdown(
        f"""<div class="section-title">{icon} {label}</div>""",
        unsafe_allow_html=True,
    )

def get_action_handlers():
    """Define actions with their labels, descriptions, and handlers"""
    return {
        "rebuild_kb": {
            "label": "Rebuild Knowledge Base",
            "description": "Refresh data sources and update embeddings.",
            "handler": lambda: handle_rebuild_kb()
        },
        "load_kb": {
            "label": "Load Knowledge Base", 
            "description": "Load previously saved vectors/config.",
            "handler": lambda: handle_load_kb()
        },
        "clear_chat": {
            "label": "Clear Conversation",
            "description": "Reset the current chat context.",
            "handler": lambda: handle_clear_chat()
        },
        "review_vto": {
            "label": "Review VTO",
            "description": "Open Vision/Traction Organizer checklist.",
            "handler": lambda: handle_review_vto()
        },
        "org_check": {
            "label": "Organizational Checkup",
            "description": "Run the EOS health questionnaire.",
            "handler": lambda: handle_org_checkup()
        }
    }

def handle_rebuild_kb():
    """Handler for rebuild knowledge base action"""
    with st.spinner("Rebuilding knowledge base..."):
        success = st.session_state.coach.setup_knowledge_base(force_rebuild=True)
        if success:
            st.success("Knowledge base rebuilt!")
    st.session_state["last_action"] = "Rebuild KB"

def handle_load_kb():
    """Handler for load knowledge base action"""
    success = st.session_state.coach.setup_knowledge_base(force_rebuild=False)
    if success:
        st.info("Loaded knowledge base configuration.")
    st.session_state["last_action"] = "Load KB"

def handle_clear_chat():
    """Handler for clear conversation action"""
    st.session_state.chat_history = []
    st.session_state.coach.clear_conversation()
    st.toast("Conversation cleared.", icon="🧼")
    st.session_state["last_action"] = "Clear Chat"
    st.rerun()

def handle_review_vto():
    """Handler for review VTO action"""
    st.session_state.show_vto_modal = True
    st.toast("Opening VTO review…", icon="📑")
    st.session_state["last_action"] = "Review VTO"
    st.rerun()

def handle_org_checkup():
    """Handler for organizational checkup action"""
    st.session_state.show_checkup_modal = True
    st.toast("Launching checkup…", icon="📝")
    st.session_state["last_action"] = "Organizational Checkup"
    st.rerun()

def main():
    """Main Streamlit application"""
    st.set_page_config(
        page_title="EOS Coach",
        page_icon="🧭",
        layout="wide"
    )
    
    # ---------- THEME + SIDEBAR CSS ----------
    SIDEBAR_CSS = """
    <style>
    /* tighten sidebar width a bit (optional) */
    section[data-testid="stSidebar"] { width: 320px !important; }
    @media (max-width: 1200px){
      section[data-testid="stSidebar"] { width: 300px !important; }
    }
    /* remove default list padding */
    ul, ol { padding-left: 1rem; }

    /* section title row */
    .section-title {
      display: flex; align-items: center; gap: 8px;
      font-weight: 700; font-size: 0.95rem;
      text-transform: uppercase; letter-spacing: .02em;
      color: #374151; /* gray-700 */
      margin: 4px 0 6px 0;
    }
    .soft-divider { border-top: 1px solid rgba(0,0,0,0.06); margin: 10px 0 12px 0; }

    /* compact expander style */
    div[data-testid="stExpander"] > details > summary {
      padding: 6px 6px !important;
    }
    div[data-testid="stExpander"] {
      border-radius: 14px !important;
      border: 1px solid rgba(140,140,140,0.25);
      background: rgba(248,248,248,0.55);
    }
    
    /* modal backdrop */
    .modal-backdrop {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0, 0, 0, 0.5);
        z-index: 999;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    </style>
    """
    st.sidebar.markdown(SIDEBAR_CSS, unsafe_allow_html=True)
    
    st.title("EOS Coach")
    st.subheader("Your Business Coach for Implementing the Entrepreneurial Operating System")
    
    # Initialize coach
    if 'coach' not in st.session_state:
        st.session_state.coach = EOSCoach()
    
    # Initialize VTO modal state
    if 'show_vto_modal' not in st.session_state:
        st.session_state.show_vto_modal = False
    
    # Initialize VTO data if not exists
    if 'vto_data' not in st.session_state:
        st.session_state.vto_data = {
            'core_values': '',
            'core_focus': '',
            'ten_year_target': '',
            'marketing_strategy': '',
            'three_year_picture': '',
            'one_year_plan': '',
            'quarterly_rocks': '',
            'issues_list': ''
        }

    # Initialize Organizational Checkup modal state and data
    if 'show_checkup_modal' not in st.session_state:
        st.session_state.show_checkup_modal = False
    if 'checkup_answers' not in st.session_state:
        # 20 questions initialized to 0 (unanswered)
        st.session_state.checkup_answers = [0] * 20
    if 'checkup_notes' not in st.session_state:
        st.session_state.checkup_notes = [""] * 20
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
    if 'checkup_completed' not in st.session_state:
        st.session_state.checkup_completed = False
    if 'checkup_completed' not in st.session_state:
        st.session_state.checkup_completed = False
    
    # ---------- SIDEBAR CONTENT ----------
    st.sidebar.write("")  # top padding
    section_header("Setup", "📁")

    with st.sidebar.expander("Actions"):
        st.write("")  # small spacer
        
        # Get available actions
        actions = get_action_handlers()
        
        # Display actions as clickable list
        for action_key, action_data in actions.items():
            # Clickable action button with full width
            if st.button(
                action_data["label"], 
                key=f"action_{action_key}",
                use_container_width=True,
                type="secondary"
            ):
                action_data["handler"]()
            
            # Show description below the button
            st.caption(action_data["description"])
            st.write("")  # small spacer between actions

    st.sidebar.markdown('<div class="soft-divider"></div>', unsafe_allow_html=True)

    with st.sidebar.expander("About EOS", expanded=False):
        st.caption(
            "The Entrepreneurial Operating System (EOS) helps leadership teams improve **clarity**, "
            "**accountability**, and **results** through simple, practical tools."
        )
        st.markdown("**Six Key Components**")
        st.markdown(
            "- Vision\n- People\n- Data\n- Issues\n- Process\n- Traction"
        )
    
    # VTO Modal
    if st.session_state.show_vto_modal:
        # Create a modal-like effect using containers and custom CSS
        st.markdown("""
        <style>
        .vto-modal {
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.5);
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .vto-content {
            background-color: white;
            padding: 20px;
            border-radius: 10px;
            max-width: 80%;
            max-height: 80%;
            overflow-y: auto;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Modal content
        modal_container = st.container()
        with modal_container:
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.markdown("### Vision/Traction Organizer (VTO)")
                
                # Close button
                if st.button("✕ Close", key="close_vto"):
                    st.session_state.show_vto_modal = False
                    st.rerun()
                
                # VTO sections
                with st.expander("Core Values", expanded=True):
                    vto_core_values = st.text_area(
                        "What are your company's core values?",
                        value=st.session_state.vto_data['core_values'],
                        height=100,
                        key="vto_core_values"
                    )
                    st.session_state.vto_data['core_values'] = vto_core_values
                
                with st.expander("Core Focus"):
                    vto_core_focus = st.text_area(
                        "What is your company's core focus (sweet spot)?",
                        value=st.session_state.vto_data['core_focus'],
                        height=80,
                        key="vto_core_focus"
                    )
                    st.session_state.vto_data['core_focus'] = vto_core_focus
                
                with st.expander("10-Year Target"):
                    vto_ten_year = st.text_area(
                        "Where do you want to be in 10 years?",
                        value=st.session_state.vto_data['ten_year_target'],
                        height=80,
                        key="vto_ten_year"
                    )
                    st.session_state.vto_data['ten_year_target'] = vto_ten_year
                
                with st.expander("Marketing Strategy"):
                    vto_marketing = st.text_area(
                        "What's your marketing strategy?",
                        value=st.session_state.vto_data['marketing_strategy'],
                        height=80,
                        key="vto_marketing"
                    )
                    st.session_state.vto_data['marketing_strategy'] = vto_marketing
                
                with st.expander("3-Year Picture"):
                    vto_three_year = st.text_area(
                        "What does your company look like in 3 years?",
                        value=st.session_state.vto_data['three_year_picture'],
                        height=80,
                        key="vto_three_year"
                    )
                    st.session_state.vto_data['three_year_picture'] = vto_three_year
                
                with st.expander("1-Year Plan"):
                    vto_one_year = st.text_area(
                        "What are your goals for this year?",
                        value=st.session_state.vto_data['one_year_plan'],
                        height=80,
                        key="vto_one_year"
                    )
                    st.session_state.vto_data['one_year_plan'] = vto_one_year
                
                with st.expander("Quarterly Rocks"):
                    vto_rocks = st.text_area(
                        "What are your current quarterly rocks?",
                        value=st.session_state.vto_data['quarterly_rocks'],
                        height=80,
                        key="vto_rocks"
                    )
                    st.session_state.vto_data['quarterly_rocks'] = vto_rocks
                
                with st.expander("Issues List"):
                    vto_issues = st.text_area(
                        "What issues need to be solved?",
                        value=st.session_state.vto_data['issues_list'],
                        height=80,
                        key="vto_issues"
                    )
                    st.session_state.vto_data['issues_list'] = vto_issues
                
                st.markdown("---")
                col_save, col_cancel = st.columns(2)
                with col_save:
                    if st.button("Save VTO", type="primary"):
                        st.success("VTO saved successfully!")
                        st.session_state.show_vto_modal = False
                        st.rerun()
                with col_cancel:
                    if st.button("Cancel"):
                        st.session_state.show_vto_modal = False
                        st.rerun()

    # Organizational Checkup Modal - Single Question Wizard
    if st.session_state.show_checkup_modal:
        st.markdown(
            """
            <style>
            .checkup-card {
                background: white;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 8px 25px rgba(0,0,0,0.15);
                margin: 20px auto;
                max-width: 800px;
                transition: all 0.3s ease;
            }
            .progress-bar {
                background-color: #e0e0e0;
                border-radius: 10px;
                height: 8px;
                margin: 20px 0;
                overflow: hidden;
            }
            .progress-fill {
                background: linear-gradient(90deg, #4CAF50, #45a049);
                height: 100%;
                transition: width 0.5s ease;
            }
            .question-text {
                font-size: 1.2em;
                font-weight: 500;
                line-height: 1.5;
                margin: 20px 0;
                color: #2c3e50;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
        
        # Questions data

        # Questions taken from the EOS Organizational Checkup (1–5 scale)
        questions = [
            "We have a clear vision in writing that has been properly communicated and is shared by everyone in the company.",
            "Our core values are clear, and we are hiring, reviewing, rewarding, and firing around them.",
            "Our Core Focus (core business) is clear, and we keep our people, systems, and processes aligned and focused on it.",
            "Our 10-Year Target (big, long-range business goal) is clear, communicated regularly, and is shared by all.",
            "Our target market (definition of our ideal customer) is clear, and all of our marketing and sales efforts are focused on it.",
            "Our 3 Uniques (differentiators) are clear, and all of our marketing and sales efforts communicate them.",
            "We have a proven process for doing business with our customers. It has been named and visually illustrated, and all of our salespeople use it.",
            "All of the people in our organization are the ‘right people’ (they fit our culture and share our core values).",
            "Our Accountability Chart (organizational chart that includes roles/responsibilities) is clear, complete, and constantly updated.",
            "Everyone is in the ‘right seat’ (they ‘get it, want it, and have the capacity to do their jobs well’).",
            "Our leadership team is open and honest, and demonstrates a high level of trust.",
            "Everyone has Rocks (1 to 7 priorities per quarter) and is focused on them.",
            "Everyone is engaged in regular weekly meetings.",
            "All meetings are on the same day and at the same time each week, have the same agenda, start on time, and end on time.",
            "All teams clearly identify, discuss, and solve issues for the long-term greater good of the company.",
            "Our Core Processes are documented, simplified, and followed by all to consistently produce the results we want.",
            "We have systems for receiving regular feedback from customers and employees, so we always know their level of satisfaction.",
            "A Scorecard for tracking weekly metrics/measurables is in place.",
            "Everyone in the organization has at least one number they are accountable for keeping on track each week.",
            "We have a budget and are monitoring it regularly (e.g., monthly or quarterly).",
        ]

        # Modal header
        col1, col2 = st.columns([6, 1])
        with col1:
            st.markdown("### Organizational Checkup")
        with col2:
            if st.button("✕", key="close_checkup", help="Close"):
                st.session_state.show_checkup_modal = False
                st.session_state.current_question = 0
                st.session_state.checkup_completed = False
                st.rerun()

        # Check if we're showing summary or individual questions
        if not st.session_state.checkup_completed:
            current_q = st.session_state.current_question
            total_questions = len(questions)
            
            # Progress indicator
            progress = (current_q / total_questions) * 100
            st.markdown(f"**Question {current_q + 1} of {total_questions}**")
            st.markdown(f'<div class="progress-bar"><div class="progress-fill" style="width: {progress}%"></div></div>', 
                       unsafe_allow_html=True)
            
            # Current question card
            st.markdown('<div class="checkup-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="question-text">{questions[current_q]}</div>', unsafe_allow_html=True)
            
            # Score selection (1-5)
            st.markdown("**Rate from 1 (weak) to 5 (strong):**")
            current_answer = st.session_state.checkup_answers[current_q]
            
            # Create radio buttons for scoring
            col1, col2, col3, col4, col5 = st.columns(5)
            cols = [col1, col2, col3, col4, col5]
            
            for i, col in enumerate(cols, 1):
                with col:
                    if st.button(str(i), key=f"score_{current_q}_{i}", 
                               type="primary" if current_answer == i else "secondary"):
                        st.session_state.checkup_answers[current_q] = i
                        # Auto-advance to next question
                        if current_q < total_questions - 1:
                            st.session_state.current_question += 1
                        else:
                            st.session_state.checkup_completed = True
                        st.rerun()
            
            # Show current selection
            if current_answer > 0:
                st.success(f"Selected: {current_answer}")
            
            # Notes field
            note_value = st.session_state.checkup_notes[current_q]
            new_note = st.text_area("Notes (optional)", value=note_value, key=f"note_{current_q}")
            if new_note != note_value:
                st.session_state.checkup_notes[current_q] = new_note
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Navigation buttons
            col1, col2, col3 = st.columns([1, 2, 1])
            with col1:
                if current_q > 0:
                    if st.button("← Back", key="prev_question"):
                        st.session_state.current_question -= 1
                        st.rerun()
            with col3:
                if current_q < total_questions - 1:
                    if st.button("Next →", key="next_question", disabled=current_answer == 0):
                        st.session_state.current_question += 1
                        st.rerun()
                else:
                    if st.button("Finish", key="finish_checkup", disabled=current_answer == 0):
                        st.session_state.checkup_completed = True
                        st.rerun()
        
        else:
            # Summary screen
            st.markdown("## 🎉 Checkup Complete!")
            
            # Calculate scores
            answered = [a for a in st.session_state.checkup_answers if a in [1,2,3,4,5]]
            total_items = len(questions)
            weighted_sum = sum(st.session_state.checkup_answers)
            max_score = total_items * 5
            percentage = (weighted_sum / max_score) * 100 if total_items else 0
            average = weighted_sum / total_items if total_items else 0
            
            # Score display
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Overall Score", f"{percentage:0.1f}%")
            with col2:
                st.metric("Average Rating", f"{average:0.1f}/5")
            
            # Component breakdown
            component_map = {
                "Vision": [0,1,2,3,4,5,6],
                "People": [7,8,9,10],
                "Data": [17,18,19],
                "Issues": [14],
                "Process": [15,16],
                "Traction": [11,12,13],
            }
            
            st.markdown("### Component Breakdown")
            for comp, idxs in component_map.items():
                comp_sum = sum(st.session_state.checkup_answers[j] for j in idxs)
                comp_max = len(idxs) * 5
                comp_pct = (comp_sum / comp_max * 100) if comp_max else 0
                st.progress(comp_pct/100, text=f"{comp}: {comp_pct:0.0f}%")
            
            # Action buttons
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Start Over", key="restart_checkup"):
                    st.session_state.current_question = 0
                    st.session_state.checkup_completed = False
                    st.session_state.checkup_answers = [0] * 20
                    st.session_state.checkup_notes = [""] * 20
                    st.rerun()
            
            with col2:
                # Download CSV
                import io, csv
                buf = io.StringIO()
                writer = csv.writer(buf)
                writer.writerow(["Question #", "Question", "Score", "Notes"])
                for i, q in enumerate(questions):
                    writer.writerow([i+1, q, st.session_state.checkup_answers[i], st.session_state.checkup_notes[i]])
                writer.writerow([])
                writer.writerow(["Overall Score", f"{percentage:0.1f}%"])
                writer.writerow(["Average Rating", f"{average:0.1f}/5"])
                csv_bytes = buf.getvalue().encode('utf-8')
                st.download_button(
                    "Download Results",
                    data=csv_bytes,
                    file_name="organizational_checkup.csv",
                    mime="text/csv",
                    key="download_results",
                )
            
            with col3:
                if st.button("Close", key="close_summary"):
                    st.session_state.show_checkup_modal = False
                    st.session_state.current_question = 0
                    st.session_state.checkup_completed = False
                    st.rerun()



    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    # Sample questions
    with st.expander("💡 Sample Questions to Get Started"):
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

    # Display conversation history
    for i, exchange in enumerate(st.session_state.chat_history):
        with st.container():
            # User message
            with st.chat_message("user"):
                st.write(exchange["question"])
            
            # Assistant response
            with st.chat_message("assistant"):
                st.write(exchange["response"])

    # Chat input - positioned above Clear Chat button
    st.markdown("---")
    
    # Use a form to enable Enter key submission and automatic clearing
    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_input("What's on your mind about EOS?", placeholder="Ask me anything about implementing EOS...")
        submitted = st.form_submit_button("Send", type="primary")
    
    if submitted and user_input:
        with st.spinner("Thinking..."):
            result = st.session_state.coach.coach(user_input, st.session_state.vto_data)
        
        # Add to conversation history
        st.session_state.chat_history.append({
            "question": user_input,
            "response": result["response"],
            "sources": result["sources"]
        })
        
        # Keep only last 20 conversations
        if len(st.session_state.chat_history) > 20:
            st.session_state.chat_history = st.session_state.chat_history[-20:]
        
        st.rerun()

    # Clear chat button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🗑️ Clear Chat", help="Clear conversation history"):
            st.session_state.messages = [
                {"role": "assistant", "content": "Hello! I'm your EOS Coach, here to help you implement the Entrepreneurial Operating System in your business. What would you like to work on today?"}
            ]
            st.session_state.chat_history = []
            st.rerun()
    # Footer
    st.markdown("---")
    st.markdown("*Based on 'Traction: Get a Grip on Your Business' by Gino Wickman*")
    st.markdown("*This coach helps you implement EOS concepts through interactive conversation*")

if __name__ == "__main__":
    main()
