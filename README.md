# 🏗️ Technical Case Study: AgenticSearch (Challenge A)

**AgenticSearch** is a high-performance, asynchronous Research Agent designed for deep-web data synthesis and contextual memory retention. This project explores the intersection of **Browser Automation (Playwright)**, **Localized Vector Search (FastEmbed)**, and **High-Speed Inference (Groq)**.

🚀 **[Live Demo: Try AgenticSearch on Hugging Face](https://huggingface.co/spaces/NEXAS/challenge-a)**


---

## 🔬 Architectural Decisions & Rationale

### 1. High-Fidelity Web Intelligence (Playwright vs. Static Scraping)
Traditional search agents often rely on `requests` or `BeautifulSoup`, which fail on modern **Single Page Applications (SPAs)** and JavaScript-heavy sites (React, Next.js, Vue). 
*   **Decision**: Integrated **Playwright (Chromium)** for browser-level automation.
*   **Rationale**: By using a headless browser, the agent handles hydration, dynamic content loading, and user-agent rotation, ensuring that no data is missed from high-intelligence sources that require JS execution.
*   **Semantic Filtering**: Post-crawl, the system uses **Trafilatura** for real-time text mining, effectively stripping boilerplate (ads, headers, footers) to reduce noise in the LLM's context window.

### 2. MemoryOS: On-Device Vector RAG
To minimize latency and avoid external API dependencies for basic memory, I implemented a **Local Semantic Ledger**:
*   **FastEmbed (BGE-Small-v1.5)**: Optimized ONNX runtime for ultra-fast, local similarity search.
*   **Persistence**: A JSON-serialized vector storage system that maintains a "Fact Registry" across user sessions.
*   **Contextual Routing**: The agent uses this memory to resolve cross-query references (e.g., "Tell me more about *that* company we just discussed").

### 3. Asynchronous Orchestration
Performance was a core requirement. The system uses Python's **`asyncio`** to handle concurrent search and crawl tasks.
*   **Non-blocking Execution**: The Search Optimizer, Web Crawler, and LLM Synthesis agents operate in a non-blocking pool, reducing total report generation time by ~40%.
*   **Groq Llama-3.3-70B**: Leveraging 300+ token/sec inference speeds to transform raw HTML into structured intelligence reports in sub-second intervals.

---

## 🐳 Deployment & DevOps
The project is containerized using a **multi-stage Docker build** specifically optimized for **Hugging Face Spaces**:
*   **Chromium Binary Management**: Automated installation of recursive Linux dependencies for headless browser stability.
*   **Production Hardening**: Integrated CORS/XSRF protection and production-grade Streamlit configurations.

---

## ⚙️ Core Technical Stack
*   **Inference**: Groq (Llama-3.1-8b, Llama-3.3-70B)
*   **Automation**: Playwright (Deep Crawl Mode)
*   **Semantic Extraction**: Trafilatura
*   **Vector Engine**: FastEmbed (BGE-Small-EN-v1.5)
*   **Orchestration**: Python AsyncIO + Streamlit

---

*Project by **Naresh Kumar Lahajal** - Advanced Agentic AI Engineering.*
