import asyncio
import sys
import os

sys.path.append(os.getcwd())

from backend.services.llm import detect_ai_text

async def test_comprehensive():
    """Test AI detection across various text types"""
    
    test_cases = [
        {
            "name": "Clear AI Text (Formal)",
            "text": """In the contemporary landscape of digital evolution, the intersection of artificial intelligence and human creativity has reached a pivotal juncture. It is imperative to realize that the fundamental paradigms of communication are undergoing a profound transformation. Furthermore, one must consider the implications of this paradigm shift.""",
            "expected": "AI"
        },
        {
            "name": "Clear Human Text (Casual)",
            "text": "I went to the store today and bought some apples. It was a nice day. The weather was good and I ran into an old friend from college.",
            "expected": "Human"
        },
        {
            "name": "Human Text (Personal)",
            "text": "God, I can't believe it's already 2:30 PM! I was supposed to call Sarah at lunch but forgot. She's gonna kill me. Anyway, the pizza was amazing — way better than the usual place we go to.",
            "expected": "Human"
        },
        {
            "name": "AI Text (Technical)",
            "text": """Machine learning algorithms have demonstrated remarkable efficacy in a wide variety of domains. The optimization of neural network architectures has yielded significant improvements in computational efficiency. Additionally, the application of transfer learning techniques has enabled practitioners to leverage pre-trained models effectively.""",
            "expected": "AI"
        },
        {
            "name": "Mixed Quality",
            "text": "The study examined how AI impacts society. Results show mixed outcomes—some positive, some not so much. We looked at education, healthcare, and honestly, the findings were kinda surprising.",
            "expected": "Human"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n{'='*60}")
        print(f"Test: {test_case['name']}")
        print(f"Expected: {test_case['expected']}")
        print(f"{'='*60}")
        
        try:
            result = await detect_ai_text(test_case['text'])
            ai_prob = result.get('ai_probability', 0)
            verdict = result.get('verdict_label', 'Unknown')
            reasoning = result.get('reasoning', '')
            
            print(f"AI Probability: {ai_prob}%")
            print(f"Verdict: {verdict}")
            print(f"Reasoning: {reasoning}")
            print(f"Top Indicators: {result.get('top_indicators', [])}")
            
            # Validate expectations
            is_correct = False
            if test_case['expected'] == 'AI' and ai_prob > 50:
                is_correct = True
            elif test_case['expected'] == 'Human' and ai_prob < 50:
                is_correct = True
            
            status = "✓ CORRECT" if is_correct else "✗ INCORRECT"
            print(f"\nStatus: {status}")
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_comprehensive())
