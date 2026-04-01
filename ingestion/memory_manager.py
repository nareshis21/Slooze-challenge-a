import json
import os
import datetime
import numpy as np

try:
    from fastembed import TextEmbedding
    HAS_FASTEMBED = True
except ImportError:
    HAS_FASTEMBED = False

class AdaptiveMemoryManager:
    """
    Advanced Memory System with Metadata Filtering and Semantic Search (ONNX).
    """
    def __init__(self, persistence_path="memory.json"):
        self.persistence_path = persistence_path
        self.memories = self._load_from_disk()
        self.embed_model = TextEmbedding() if HAS_FASTEMBED else None

    def _load_from_disk(self):
        try:
            if os.path.exists(self.persistence_path):
                with open(self.persistence_path, "r") as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_to_disk(self):
        try:
            with open(self.persistence_path, "w") as f:
                json.dump(self.memories, f, indent=2)
        except Exception:
            pass

    def clear(self):
        self.memories = []
        self._save_to_disk()

    def get_embedding(self, text: str):
        if not self.embed_model: return None
        try:
            return list(next(self.embed_model.embed([text])))
        except:
            return None

    def retrieve_context(self, current_query: str, llm):
        """
        Retrieves relevant context from memory based on semantic similarity.
        """
        if not self.memories: return ""
        
        query_vec = self.get_embedding(current_query)
        if query_vec:
            scores = []
            for m in self.memories:
                if "vec" in m and m["vec"]:
                    # Cosine similarity (normalized dot product if vectors are normalized)
                    sim = np.dot(query_vec, m["vec"])
                    scores.append((sim, m["fact"]))
            scores.sort(key=lambda x: x[0], reverse=True)
            top_memories = [s[1] for s in scores[:5]]
        else:
            # Fallback to recent memories if embedding fails
            top_memories = [m["fact"] for m in self.memories[-10:]]

        prompt = f"Key Memories:\n" + "\n".join(top_memories) + f"\n\nContext for query: {current_query}"
        return llm.get_completion(prompt, system_message="Extract and filter relevant historical context for the current user query.")

    def update_memory(self, query: str, answer: str, llm):
        """
        Extracts facts from an interaction and persists them to disk.
        """
        prompt = f"Extract 1-3 concise, objective facts from this interaction: Q: {query} A: {answer[:300]}"
        new_facts_raw = llm.get_completion(prompt, system_message="Extract facts.")
        
        if new_facts_raw and "NONE" not in new_facts_raw.upper():
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            for fact in [f.strip("- ") for f in new_facts_raw.split("\n") if f.strip()]:
                self.memories.append({
                    "timestamp": timestamp,
                    "fact": fact,
                    "vec": self.get_embedding(fact)
                })
            # Keep most recent 100 facts
            self.memories = self.memories[-100:]
            self._save_to_disk()
