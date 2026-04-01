# Challenge A: Naresh AI Submission - AgenticSearch

AgenticSearch is a high-performance, modular AI Search Agent built with Streamlit, Groq (Llama 3), and Playwright. It leverages a persistent MemoryOS ledger to retain contextual facts across sessions, providing grounded and synthesized intelligence reports from the live web.

## Core Features and Enhancements

*   **Adaptive Routing**: Automatically detects user intent to either perform a broad web search or crawl a specific target URL directly.
*   **Persistent MemoryOS**:
    *   Semantic fact extraction after every successful research interaction.
    *   Local storage in `memory.json` using ONNX-based vector embeddings (FastEmbed).
    *   Automatic historical context retrieval to resolve pronouns and follow-up queries.
*   **Multi-Agent Synthesis**:
    *   **Search Agent**: Leverages DuckDuckGo for real-time indexing.
    *   **Crawl Agent**: Uses a headless Chromium browser (Playwright) and Trafilatura for semantic noise reduction on modern JS-heavy sites.
    *   **Routing Agent**: Refines and directs search efforts based on user query analysis.
*   **Hugging Face Optimized**: Specifically configured for zero-configuration deployment on HF Spaces with CORS/XSRF protections enabled.

## Prerequisites

1.  Python 3.10 or higher.
2.  Groq API Key: Get yours at console.groq.com.
3.  Playwright Browser: `playwright install chromium`.

## Installation and Setup

### 1. Clone the Project
Navigate to the AgenticSearch directory:
```bash
cd challenge-a/AgenticSearch
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install Playwright Browsers
```bash
playwright install chromium
```

### 4. Configure Environment
Create a .env file:
```env
GROQ_API_KEY=your_groq_api_key_here
```

## How to Use the Agent

### Web Interface (Streamlit)
Launch the premium research portal:
```bash
streamlit run app.py
```

### Research via CLI
You can also run search tests directly from the source:
```bash
python -m processor.search_engine
python -m processor.crawler
```

## Modular Package Structure

*   **app.py**: Primary Streamlit entry point.
*   **agent/**: Core agentic logic and Groq LLM client.
*   **processor/**: Scraping, crawling, and search engine integration.
*   **ingestion/**: Semantic MemoryOS management and persistence.

## Deployment via Docker

1.  Build the image: `docker build -t agentic-search-naresh .`
2.  Run the container: `docker run -p 7860:7860 --env-file .env agentic-search-naresh`

Author: Naresh Kumar Lahajal
Version: 1.2.0 (Modular Edition)
