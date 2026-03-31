import asyncio
from duckduckgo_search import AsyncDDGS
import json

async def test():
    query = "Eiffel Tower height"
    print(f"Testing ASYNC search for: {query}")
    try:
        async with AsyncDDGS() as ddgs:
            results = [r async for r in ddgs.text(query, max_results=5)]
            print(f"Found {len(results)} results")
            for r in results:
                print(f"- {r.get('title')}: {r.get('href')}")
    except Exception as e:
        print(f"Async Search FAILED: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test())
