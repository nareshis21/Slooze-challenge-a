import json
import os
from .llm_client import GroqClient
from processor.search_engine import search_web
from processor.crawler import crawl_url
from ingestion.memory_manager import AdaptiveMemoryManager

class WebSearchAgent:
    """
    Orchestrates the web research process, including query routing, 
    crawling, and semantic fact persistence (MemoryOS).
    """
    def __init__(self, api_key=None, model=None, memory=None):
        self.llm = GroqClient(api_key=api_key, model=model)
        self.memory_manager = memory if memory else AdaptiveMemoryManager()

    def _route_input(self, user_input: str):
        """
        Refines and routes the user query based on both user input and past memory context.
        """
        memory_context = self.memory_manager.retrieve_context(user_input, self.llm)
        
        system_msg = (
            "You are an Intelligent Routing Agent. Decide if the user wants to 'search' or 'crawl_only'. "
            "Use context to resolve pronouns. OUTPUT MUST BE IN JSON."
        )
        prompt = f"Context:\n{memory_context}\n\nInput: {user_input}\n\nJSON:"
        
        response = self.llm.get_json_completion(prompt, system_message=system_msg)
        try:
            return json.loads(response)
        except:
            return {"action": "search", "refined_query": user_input}

    def _summarize_source(self, query: str, content: str, source_name: str):
        """
        Extracts top-k most relevant information from a specific source content based on the user query.
        """
        prompt = f"Query: {query}\nSource: {source_name}\nContent:\n{content[:4000]}\n\nSummary:"
        return self.llm.get_completion(prompt, system_message="Summarize source.")

    def run(self, query: str, deep_search: bool = False, status_callback=None):
        """
        Starts the end-to-end agentic research process.
        """
        if status_callback: status_callback("🧠 Consulting MemoryOS Ledger...")
        
        is_url = query.strip().startswith("http://") or query.strip().startswith("https://")
        
        if is_url:
            action = "crawl_only"
            target_url = query.strip()
            refined_query = query
        else:
            routing = self._route_input(query)
            action = routing.get("action", "search")
            refined_query = routing.get("refined_query", query)
            target_url = routing.get("target_url")
        
        context = ""
        search_results = []

        if action == "crawl_only" and target_url:
            if status_callback: status_callback(f"🕸️ Crawling URL directly...")
            content = crawl_url(target_url)
            if content:
                context = self._summarize_source("Extract the main information or summarize this page.", content, target_url)
                search_results = [{"title": "Direct Link", "link": target_url}]
            else:
                context = "Failed to crawl the provided URL."
        else:
            if status_callback: status_callback(f"🔍 Searching: {refined_query}")
            search_results = search_web(refined_query, max_results=5)
            # Use top 3 results for deep search, else only the first
            for i, res in enumerate(search_results[:3] if deep_search else search_results[:1]):
                if deep_search:
                    content = crawl_url(res['link'])
                    summary = self._summarize_source(query, content or res['snippet'], res['title'])
                    context += f"Source {i+1}: {summary}\n"
                else:
                    context += f"Source {i+1}: {res['snippet']}\n"

        if status_callback: status_callback("🎨 Synthesizing with context...")
        mem_ctx = self.memory_manager.retrieve_context(query, self.llm)
        
        final_prompt = f"Previous Context: {mem_ctx}\n\nFindings: {context}\n\nUser: {query}\n\nReport:"
        answer = self.llm.get_completion(final_prompt, system_message="Synthesize cited report.")
        
        # Finally, extract and update memory with the new interaction
        self.memory_manager.update_memory(query, answer, self.llm)
        return answer, search_results
