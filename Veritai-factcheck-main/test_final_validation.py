#!/usr/bin/env python3
"""Final validation test for deepfake API fix"""
import requests
import io
import json
from PIL import Image

def test_deepfake_api():
    print("=" * 70)
    print("DEEPFAKE API VALIDATION TEST")
    print("=" * 70)
    
    # Create test images with different colors
    test_cases = [
        ("red_image.jpg", (255, 0, 0), "RedImage"),
        ("blue_image.jpg", (0, 0, 255), "BlueImage"),
        ("grey_image.jpg", (128, 128, 128), "GreyImage"),
    ]
    
    all_passed = True
    
    for filename, color, description in test_cases:
        print(f"\nTest Case: {description}")
        print("-" * 50)
        
        # Create test image
        img = Image.new('RGB', (64, 64), color=color)
        buf = io.BytesIO()
        img.save(buf, format='JPEG', quality=80)
        buf.seek(0)
        
        # Send to API
        try:
            r = requests.post(
                'http://localhost:8000/api/detect-deepfake/analyze',
                files={'file': (filename, buf, 'image/jpeg')},
                timeout=30
            )
            
            if r.status_code != 200:
                print(f"ERROR: HTTP {r.status_code}")
                print(r.text)
                all_passed = False
                continue
            
            data = r.json()
            
            # Check all required fields
            required_fields = {
                'verdict': (str, ['authentic', 'suspicious', 'ai_generated', 'inconclusive']),
                'verdict_label': (str, None),
                'gan_artifact_score': (int, None),
                'face_manipulation_probability': (int, None),
                'ai_generation_probability': (int, None),
                'image_type': (str, None),
                'key_evidence': (list, None),
                'reasoning': (str, None),
            }
            
            test_passed = True
            for field, (expected_type, valid_values) in required_fields.items():
                if field not in data:
                    print(f"  ✗ MISSING FIELD: {field}")
                    test_passed = False
                    all_passed = False
                else:
                    value = data[field]
                    if not isinstance(value, expected_type):
                        print(f"  ✗ WRONG TYPE {field}: expected {expected_type.__name__}, got {type(value).__name__}")
                        test_passed = False
                        all_passed = False
                    elif valid_values and value not in valid_values:
                        print(f"  ✗ INVALID VALUE {field}: {value} not in {valid_values}")
                        test_passed = False
                        all_passed = False
                    elif expected_type == int and (value < 0 or value > 100):
                        print(f"  ✗ OUT OF RANGE {field}: {value} not in [0, 100]")
                        test_passed = False
                        all_passed = False
                    else:
                        val_str = str(value)[:40] + "..." if len(str(value)) > 40 else str(value)
                        print(f"  ✓ {field}: {val_str}")
            
            if test_passed:
                print(f"Result: PASSED")
            else:
                print(f"Result: FAILED")
                
        except Exception as e:
            print(f"ERROR: {type(e).__name__}: {e}")
            all_passed = False
    
    print("\n" + "=" * 70)
    if all_passed:
        print("SUCCESS: All tests passed!")
        print("=" * 70)
        print("\nBackend fixes verified:")
        print("✓ All required JSON fields present")
        print("✓ scoring fields (gan_artifact_score, face_manipulation_probability, ai_generation_probability) are integers 0-100")
        print("✓ verdict_label field present with human-readable values")
        print("✓ image_type field present")
        print("✓ key_evidence array present (may be empty)")
        return True
    else:
        print("FAILURE: Some tests failed")
        print("=" * 70)
        return False

if __name__ == "__main__":
    success = test_deepfake_api()
    exit(0 if success else 1)
