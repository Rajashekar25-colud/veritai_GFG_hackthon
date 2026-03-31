import asyncio, os
import sys

# Add backend root to path
sys.path.append(os.getcwd())

from backend.services.llm import detect_ai_text

async def test_ai_detection():
    ai_text = """In the contemporary landscape of digital evolution, the intersection of artificial intelligence and human creativity has reached a pivotal juncture. It is imperative to realize that the fundamental paradigms of communication are undergoing a profound transformation."""
    human_text = "I went to the store today and bought some apples. It was a nice day."
    
    print("Testing AI Text...")
    result_ai = await detect_ai_text(ai_text)
    print("Result (AI):", result_ai)
    
    print("\nTesting Human Text...")
    result_human = await detect_ai_text(human_text)
    print("Result (Human):", result_human)

if __name__ == "__main__":
    asyncio.run(test_ai_detection())
