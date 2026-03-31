from duckduckgo_search import DDGS
import json

def test():
    query = "Eiffel Tower height"
    print(f"Testing search for: {query}")
    try:
        # Try with different parameters
        with DDGS() as ddgs:
            # Most recent API sometimes requires specifically calling .text
            results = list(ddgs.text(query, max_results=5))
            if not results:
                # Fallback to general search if .text is empty
                print("Results empty, trying different region...")
                results = list(ddgs.text(query, region='us-en', max_results=5))
            
            print(f"Found {len(results)} results")
            for r in results:
                print(f"- {r.get('title')}: {r.get('href')}")
    except Exception as e:
        print(f"Search FAILED: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    test()
