import streamlit as st
import asyncio
import sys
import os
from dotenv import load_dotenv

# Windows-specific fix for Playwright/asyncio NotImplementedError
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Modular Imports
from agent.agent import WebSearchAgent
from agent.llm_client import GroqClient
from ingestion.memory_manager import AdaptiveMemoryManager

# Load environment variables
load_dotenv()

# Initialize session state for memory if not exists
if "agent_memory" not in st.session_state:
    st.session_state.agent_memory = AdaptiveMemoryManager()

@st.cache_data
def get_available_models(api_key):
    """
    Fetches models using the pre-defined GroqClient.list_models() function.
    """
    try:
        # Strictly using the pre-defined list_models() from GroqClient
        temp_client = GroqClient(api_key=api_key)
        models = temp_client.list_models()
        if models:
            return sorted(models)
    except Exception:
        pass
    return ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"]

# Page configuration
st.set_page_config(
    page_title="Naresh AI Submission - AgenticSearch",
    page_icon="🔍",
    layout="wide",
)

# Custom Styling for a Premium Dark Mode
st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top left, #1e293b 0%, #0f172a 100%) !important;
        color: #f1f5f9 !important;
    }
    h1 {
        color: #60a5fa !important;
        font-family: 'Outfit', sans-serif;
        font-weight: 800 !important;
        letter-spacing: -0.05rem;
        text-shadow: 0 0 20px rgba(96, 165, 250, 0.3);
    }
    .answer-container {
        background-color: rgba(30, 41, 59, 0.5);
        padding: 30px;
        border-radius: 20px;
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-left: 8px solid #2563eb;
        margin-top: 25px;
    }
    .source-card {
        padding: 15px;
        background-color: rgba(30, 41, 59, 0.4);
        border-radius: 15px;
        margin-bottom: 10px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .brand-text {
        font-size: 1.5rem;
        font-weight: 900;
        background: linear-gradient(90deg, #60a5fa, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<div class="brand-text">NARESH AI</div>', unsafe_allow_html=True)
    st.divider()
    
    # API Key Input
    groq_api_key = st.text_input("Groq API Key", type="password", value=os.getenv("GROQ_API_KEY", ""))
    
    # Dynamic Model selection
    available_models = get_available_models(groq_api_key)
    model_choice = st.selectbox(
        "Model Architecture",
        available_models,
        index=available_models.index("llama-3.3-70b-versatile") if "llama-3.3-70b-versatile" in available_models else 0
    )
    
    deep_search_mode = st.toggle("Deep Research Mode", value=False)
    
    st.divider()
    st.markdown("### 🧠 Memory Ledger")
    if st.button("Clear Long-term Memory"):
        st.session_state.agent_memory.clear()
        st.rerun()
    
    mems = st.session_state.agent_memory.memories
    if mems:
        for m in reversed(mems[-5:]):
            timestamp = m.get('timestamp', 'Recent')
            with st.expander(f"🕒 {timestamp}"):
                st.write(m.get('fact', '...'))

# Header
st.title("Naresh AI Submission - AgenticSearch")
st.subheader("Challenge A: Real-time Multi-agent Web Synthesis")

# Research Input
query = st.text_input("What would you like to investigate?", placeholder="Enter research query or direct URL...")

if st.button("Generate Intelligence Report"):
    if not query:
        st.warning("Please enter a research query!")
    elif not groq_api_key:
        st.error("Please provide a Groq API Key.")
    else:
        with st.status("Analyzing web landscape...", expanded=True) as status:
            try:
                agent = WebSearchAgent(
                    api_key=groq_api_key, 
                    model=model_choice, 
                    memory=st.session_state.agent_memory
                )
                
                def update_status(text):
                    status.write(text)

                answer, search_results = agent.run(query, deep_search=deep_search_mode, status_callback=update_status)
                
                if search_results:
                    status.update(label="✅ Analysis Complete!", state="complete", expanded=False)
                    st.markdown('<div class="answer-container">', unsafe_allow_html=True)
                    st.markdown("### 💡 Synthesis Result")
                    st.markdown(answer)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    st.markdown("### 📚 Supporting Sources")
                    for i, res in enumerate(search_results, 1):
                        st.markdown(f"""
                        <div class="source-card">
                            <strong>[{i}] {res['title']}</strong><br>
                            <a href="{res['link']}" target="_blank" style="color: #60a5fa; font-size: 0.9rem;">🔗 {res['link']}</a>
                        </div>
                        """, unsafe_allow_html=True)
                            
            except Exception as e:
                st.error(f"Error encountered: {e}")

# Footer
st.divider()
st.markdown("<p style='text-align: center; color: #64748b;'>Built by <b>Naresh Kumar Lahajal</b> • Challenge A Submission</p>", unsafe_allow_html=True)
