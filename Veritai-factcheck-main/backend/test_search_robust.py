import asyncio
from backend.services.search import search_web

async def test():
    query = "The Eiffel Tower grows in the summer"
    print(f"Testing ROBUST search for: {query}")
    results = await search_web(query)
    print(f"Found {len(results)} results")
    for r in results:
        print(f"- {r['title']} ({r['url']})")
        print(f"  Snippet: {r['snippet'][:100]}...")

if __name__ == "__main__":
    asyncio.run(test())
