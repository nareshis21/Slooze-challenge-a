try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

def search_web(query: str, max_results: int = 5):
    """
    Searches the web using DuckDuckGo and returns a list of result dictionaries.
    Each result contains 'title', 'link', and 'snippet'.
    """
    results = []
    try:
        with DDGS() as ddgs:
            # Perform text search
            search_gen = ddgs.text(query, max_results=max_results)
            for r in search_gen:
                results.append({
                    "title": r.get("title"),
                    "link": r.get("href"),
                    "snippet": r.get("body")
                })
    except Exception as e:
        print(f"Error during search: {e}")
    
    return results

if __name__ == "__main__":
    test_query = "Search Agent Architecture"
    print(f"Testing search for: {test_query}")
    results = search_web(test_query)
    for i, res in enumerate(results, 1):
        print(f"\nResult {i}: {res['title']} ({res['link']})")
