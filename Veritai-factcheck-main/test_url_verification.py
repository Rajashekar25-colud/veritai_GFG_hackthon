#!/usr/bin/env python3
"""Test URL detection and scraping in the verify endpoint"""
import requests
import json
import sys

# Fix Windows encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_url_verification():
    print("=" * 70)
    print("URL DETECTION & VERIFICATION TEST")
    print("=" * 70)
    
    test_cases = [
        {
            "name": "Government domain (safe)",
            "url": "https://www.telangana.gov.in/",
            "expected_risk": "safe"
        },
        {
            "name": "Wikipedia (safe)",
            "url": "https://en.wikipedia.org/wiki/Artificial_intelligence",
            "expected_risk": "safe"
        },
        {
            "name": "Suspicious TLD",
            "url": "https://free-money-now.tk/claim-prize",
            "expected_risk": "medium"
        },
    ]
    
    for test in test_cases:
        print(f"\nTest: {test['name']}")
        print(f"URL: {test['url']}")
        print("-" * 70)
        
        try:
            # Start verification with URL
            resp = requests.post(
                'http://localhost:8000/api/verify',
                json={'text': test['url']},
                stream=True,
                timeout=60
            )
            
            if resp.status_code != 200:
                print(f"[ERROR] HTTP {resp.status_code}")
                continue
            
            # Parse SSE stream
            events = []
            for line in resp.iter_lines():
                if line.startswith(b'data: '):
                    try:
                        data = json.loads(line[6:])
                        events.append(data)
                        
                        # Show URL safety event
                        if data.get('type') == 'url_safety':
                            print(f"\n[SAFETY] URL Safety Check:")
                            safety = data['data']
                            print(f"   Risk Level: {safety['risk_level'].upper()}")
                            print(f"   Domain: {safety['domain']}")
                            if safety['risk_reasons']:
                                print(f"   Reasons:")
                                for r in safety['risk_reasons']:
                                    print(f"      * {r}")
                            
                            # Check if risk level matches expectation
                            if safety['risk_level'] == test['expected_risk']:
                                print(f"   [OK] Matches expected: {test['expected_risk']}")
                            else:
                                print(f"   [WARN] Expected {test['expected_risk']}, got {safety['risk_level']}")
                        
                        # Show step progress
                        elif data.get('type') == 'step':
                            print(f"[STEP {data['step']}] {data['msg']}")
                        
                        # Show errors
                        elif data.get('type') == 'error':
                            print(f"[ERROR] {data['message']}")
                        
                        # Show final result
                        elif data.get('type') == 'result':
                            result = data['data']
                            if result.get('url_safety'):
                                print(f"\n[SUCCESS] Final result includes url_safety data")
                                print(f"  Claims found: {result['summary']['total_claims']}")
                            else:
                                print(f"\n[SUCCESS] Analysis complete - {result['summary']['total_claims']} claims")
                    
                    except json.JSONDecodeError:
                        pass
            
            if not events:
                print("[ERROR] No events received from server")
        
        except requests.Timeout:
            print("[ERROR] Request timeout")
        except Exception as e:
            print(f"[ERROR] {type(e).__name__}: {e}")
    
    print("\n" + "=" * 70)
    print("Test completed")
    print("=" * 70)

if __name__ == "__main__":
    test_url_verification()
