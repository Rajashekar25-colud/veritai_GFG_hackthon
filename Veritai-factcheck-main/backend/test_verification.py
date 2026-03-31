import asyncio, typing
import os
from backend.services.search import search_web
from backend.services.llm import extract_claims, verify_claim

async def test():
    claim = "The human body is 21 % water"
    print(f"Testing claim: {claim}")
    
    # Test Search
    results = await search_web(claim, max_results=3)
    print("\nSearch Results:")
    for i, r in enumerate(results):
        print(f"{i+1}. {r['title']} ({r['url']})")
        print(f"   Snippet: {typing.cast(typing.Any, r['snippet'])[:100]}...")
        
    # Test Verification
    verdict = await verify_claim(claim, results)
    print("\nVerification Verdict:")
    print(verdict)

if __name__ == "__main__":
    # Ensure CWD is backend
    import sys
    sys.path.append(os.getcwd())
    asyncio.run(test())
