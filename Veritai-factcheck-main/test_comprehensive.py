#!/usr/bin/env python3
"""Comprehensive test of all fact-check features"""
import requests
import json
from PIL import Image
from io import BytesIO
import time

BASE_URL = "http://localhost:8000/api"

def test_url_safety_headers():
    """Test URL safety checking"""
    print("\n" + "="*70)
    print("TEST 1: URL SAFETY CHECKING")
    print("="*70)
    
    test_urls = [
        ("https://www.telangana.gov.in", "safe"),
        ("https://en.wikipedia.org/wiki/AI", "safe"),
        ("https://free-money-now.tk/claim", "high"),
    ]
    
    for url, expected_risk in test_urls:
        print(f"\nTesting: {url}")
        print(f"Expected risk: {expected_risk}")
        
        # We'll test this by trying to fact-check it
        payload = {"text": url}
        try:
            # Just initiate the request to see if URL detection happens
            resp = requests.post(f"{BASE_URL}/verify/", 
                               json=payload, 
                               timeout=5,
                               stream=True)
            print(f"Response status: {resp.status_code}")
        except requests.exceptions.Timeout:
            print("Verify endpoint timed out (expected for actual fact-checking)")
        except Exception as e:
            print(f"Error: {e}")

def test_deepfake_detection():
    """Test deepfake detection with various images"""
    print("\n" + "="*70)
    print("TEST 2: DEEPFAKE DETECTION")
    print("="*70)
    
    test_images = [
        ("red", (255, 0, 0)),
        ("blue", (0, 0, 255)),
        ("grey", (128, 128, 128)),
    ]
    
    for name, color in test_images:
        print(f"\nTesting: {name} image")
        
        # Create test image
        img = Image.new('RGB', (100, 100), color=color)
        buf = BytesIO()
        img.save(buf, format='JPEG', quality=85)
        buf.seek(0)
        
        # Send to deepfake endpoint
        files = {'file': ('test.jpg', buf, 'image/jpeg')}
        try:
            resp = requests.post(f"{BASE_URL}/detect-deepfake/analyze", 
                               files=files, 
                               timeout=120)
            if resp.status_code == 200:
                data = resp.json()
                print(f"✓ Status 200")
                print(f"  Verdict: {data.get('verdict')}")
                print(f"  Label: {data.get('verdict_label')}")
                print(f"  AI prob: {data.get('ai_generation_probability')}%")
                print(f"  GAN score: {data.get('gan_artifact_score')}")
                
                # Check all required fields
                required = ['verdict', 'verdict_label', 'gan_artifact_score', 
                           'face_manipulation_probability', 'ai_generation_probability',
                           'image_type', 'key_evidence', 'reasoning']
                missing = [f for f in required if f not in data]
                if missing:
                    print(f"  ⚠ Missing fields: {missing}")
                else:
                    print(f"  ✓ All 8 required fields present")
            else:
                print(f"✗ Status {resp.status_code}")
                print(f"  Response: {resp.text[:200]}")
        except Exception as e:
            print(f"✗ Error: {e}")

def test_ai_detection():
    """Test AI text detection"""
    print("\n" + "="*70)
    print("TEST 3: AI TEXT DETECTION")
    print("="*70)
    
    test_texts = [
        ("The sky is blue because of light scattering in the atmosphere.", "human"),
        ("In the realm of artificial constructs, one might posit that certain informational units exhibit characteristic patterns perhaps indicative of systematic generation.", "possibly_ai"),
    ]
    
    for text, expected_type in test_texts:
        print(f"\nTesting: {expected_type}")
        print(f"Text: {text[:60]}...")
        
        payload = {"text": text}
        try:
            resp = requests.post(f"{BASE_URL}/detect-ai/text", 
                               json=payload, 
                               timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                print(f"✓ Status 200")
                print(f"  AI Probability: {data.get('ai_probability', 'N/A')}%")
                required_fields = ['ai_probability', 'indicators', 'reasoning']
                for field in required_fields:
                    if field in data:
                        print(f"  ✓ Has {field}")
                    else:
                        print(f"  ✗ Missing {field}")
            else:
                print(f"✗ Status {resp.status_code}")
        except Exception as e:
            print(f"✗ Error: {e}")

def test_health():
    """Test health endpoint"""
    print("\n" + "="*70)
    print("TEST 4: HEALTH CHECK")
    print("="*70)
    
    try:
        resp = requests.get("http://localhost:8000/health", timeout=10)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            print(f"✓ Backend is healthy")
        else:
            print(f"✗ Unexpected status code")
    except Exception as e:
        print(f"✗ Error: {e}")

if __name__ == "__main__":
    print("\n" + "#"*70)
    print("# FACT-CHECK SYSTEM COMPREHENSIVE TEST SUITE")
    print("#"*70)
    
    test_health()
    test_url_safety_headers()
    test_deepfake_detection()
    test_ai_detection()
    
    print("\n" + "#"*70)
    print("# TEST SUITE COMPLETE")
    print("#"*70)
