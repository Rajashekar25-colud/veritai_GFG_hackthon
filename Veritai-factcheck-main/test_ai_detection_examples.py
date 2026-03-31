import asyncio
import sys
import os

sys.path.append(os.getcwd())

from backend.services.detect_ai import detect_ai_text

async def test_ai_detection_examples():
    """Test AI detection with various example texts"""
    
    test_cases = [
        {
            "name": "Example 1: Casual Human Text - Simple Statement",
            "text": "my location is paralabally",
            "expected_verdict": "likely_human",
            "expected_range": (5, 40),  # Should be low AI probability
            "description": "Typo-filled casual statement"
        },
        {
            "name": "Example 2: Formal AI-Generated Text",
            "text": "In light of contemporary considerations, one must acknowledge that the aforementioned parameters necessitate comprehensive examination. Furthermore, it is worth noting that such paradigms require careful deliberation.",
            "expected_verdict": "likely_ai",
            "expected_range": (70, 100),  # Should be high AI probability
            "description": "Formal, hedging language with typical AI patterns"
        },
        {
            "name": "Example 3: Casual Human Text - Conversational",
            "text": "hey how are you doing today",
            "expected_verdict": "likely_human",
            "expected_range": (5, 35),
            "description": "Informal greeting, no structure"
        },
        {
            "name": "Example 4: AI Text - Structured & Hedging",
            "text": "It is important to consider the following points: First, we must examine the data. Second, one should analyze the implications. Third, it is worth noting the patterns.",
            "expected_verdict": "likely_ai",
            "expected_range": (75, 95),
            "description": "Numbered structure, hedging language, AI markers"
        },
        {
            "name": "Example 5: Human Text - Typos & Casual",
            "text": "idk man seems ok to me lol",
            "expected_verdict": "likely_human",
            "expected_range": (5, 30),
            "description": "Slang, typos (idk), informal tone"
        },
        {
            "name": "Example 6: Human Text - Stream of Consciousness",
            "text": "So like, I went to the store. And I bought milk. It was expensive. Like way too expensive honestly. But whatever.",
            "expected_verdict": "likely_human",
            "expected_range": (10, 40),
            "description": "Repetitive 'like', fragments, conversational"
        },
        {
            "name": "Example 7: Ambiguous - Mixed Signals",
            "text": "The weather is nice today. I like to go outside when it's sunny. The park near my house is beautiful.",
            "expected_verdict": "possibly_ai",
            "expected_range": (35, 60),
            "description": "Could be either, lacks strong markers"
        },
        {
            "name": "Example 8: AI Text - Generic Examples",
            "text": "For example, a company might consider implementing new strategies. Similarly, an organization could potentially benefit from such approaches. One might observe that various businesses employ comparable methodologies.",
            "expected_verdict": "likely_ai",
            "expected_range": (70, 95),
            "description": "Generic examples, hedging, repetitive structure"
        }
    ]
    
    print("=" * 80)
    print("AI DETECTION TEST SUITE")
    print("=" * 80)
    
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 80}")
        print(f"Test {i}: {test_case['name']}")
        print(f"{'=' * 80}")
        print(f"Description: {test_case['description']}")
        print(f"Text: \"{test_case['text'][:100]}...\"" if len(test_case['text']) > 100 else f"Text: \"{test_case['text']}\"")
        print(f"Expected Verdict: {test_case['expected_verdict']}")
        print(f"Expected AI Probability Range: {test_case['expected_range'][0]}-{test_case['expected_range'][1]}%")
        
        try:
            result = await detect_ai_text(test_case['text'])
            ai_prob = result.get('ai_probability', 0)
            verdict = result.get('verdict', 'unknown')
            verdict_label = result.get('verdict_label', 'Unknown')
            perp_score = result.get('perplexity_score', 0)
            burst_score = result.get('burstiness_score', 0)
            reasoning = result.get('reasoning', '')
            
            print(f"\n➜ Results:")
            print(f"  AI Probability: {ai_prob}%")
            print(f"  Verdict: {verdict}")
            print(f"  Verdict Label: {verdict_label}")
            print(f"  Perplexity Score: {perp_score}")
            print(f"  Burstiness Score: {burst_score}")
            print(f"  Reasoning: {reasoning[:150]}...")
            
            # Check if result is within expected range
            prob_in_range = test_case['expected_range'][0] <= ai_prob <= test_case['expected_range'][1]
            verdict_correct = verdict == test_case['expected_verdict']
            
            if prob_in_range and verdict_correct:
                print(f"\n✅ PASSED - Probability in range AND verdict correct")
                passed += 1
            elif prob_in_range:
                print(f"\n⚠️  PARTIAL - Probability in range but verdict was '{verdict}' (expected '{test_case['expected_verdict']}')")
                failed += 1
            else:
                print(f"\n❌ FAILED - Probability {ai_prob}% outside expected range {test_case['expected_range'][0]}-{test_case['expected_range'][1]}%")
                failed += 1
                
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            failed += 1
    
    print(f"\n\n{'=' * 80}")
    print(f"TEST SUMMARY")
    print(f"{'=' * 80}")
    print(f"Total Tests: {len(test_cases)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed / len(test_cases) * 100):.1f}%")
    print(f"{'=' * 80}\n")

if __name__ == "__main__":
    asyncio.run(test_ai_detection_examples())
