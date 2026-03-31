#!/usr/bin/env python3
"""Test the improved AI detection endpoint"""
import requests
import json

def test_ai_detection():
    print("=" * 70)
    print("AI TEXT DETECTION TEST")
    print("=" * 70)
    
    test_cases = [
        {
            "name": "Clearly AI-Generated",
            "text": "In contemporary society, it is imperative to recognize the multifaceted implications of technological advancement. Furthermore, one must consider the ramifications of digital transformation on organizational paradigms. Moreover, it is worth noting that stakeholder engagement remains a critical factor. In conclusion, these phenomena necessitate further investigation.",
        },
        {
            "name": "Clearly Human-Written",
            "text": "I woke up at 3am with this crazy idea. My brother thinks I'm nuts, but honestly? This might actually work. We tried it in 2019—failed spectacularly. But THIS time we've got better tech. Fingers crossed. Anyway, coffee first, existential doubt later lol.",
        },
        {
            "name": "Ambiguous/Mixed",
            "text": "The project started last Tuesday. We had some initial challenges. John suggested a different approach. The results were promising overall. We need to test more thoroughly. There are still some open questions. Our next meeting is Thursday.",
        },
    ]
    
    all_passed = True
    
    for test in test_cases:
        print(f"\nTest: {test['name']}")
        print("-" * 70)
        print(f"Text preview: {test['text'][:80]}...")
        print()
        
        try:
            r = requests.post(
                'http://localhost:8000/api/detect-ai/text',
                json={'text': test['text']},
                timeout=45
            )
            
            if r.status_code != 200:
                print(f"ERROR: HTTP {r.status_code}")
                print(r.text)
                all_passed = False
                continue
            
            data = r.json()
            print("Response fields:")
            print(json.dumps(data, indent=2))
            
            # Verify required fields
            required_fields = [
                'ai_probability', 'perplexity_score', 'burstiness_score',
                'perplexity_label', 'verdict', 'verdict_label', 'reasoning', 'top_indicators'
            ]
            
            missing = [f for f in required_fields if f not in data]
            if missing:
                print(f"MISSING FIELDS: {missing}")
                all_passed = False
            else:
                # Check values make sense
                ai_prob = data.get('ai_probability', 50)
                perp_score = data.get('perplexity_score', 50)
                burst_score = data.get('burstiness_score', 50)
                
                print(f"\nAnalysis Results:")
                print(f"  AI Probability: {ai_prob}%")
                print(f"  Perplexity: {perp_score} ({data.get('perplexity_label', 'Unknown')})")
                print(f"  Burstiness: {burst_score}")
                print(f"  Verdict: {data.get('verdict_label', 'Unknown')}")
                
                # Check if it's NOT defaulting to all 50s
                if ai_prob == 50 and perp_score == 50 and burst_score == 50:
                    print("  WARNING: All scores are 50 - may indicate default fallback")
                else:
                    print("  ✓ Scores show real analysis (not all defaults)")
                
        except Exception as e:
            print(f"ERROR: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✓ Test completed. Check analysis accuracy above.")
    else:
        print("✗ Some tests failed.")
    print("=" * 70)

if __name__ == "__main__":
    test_ai_detection()
