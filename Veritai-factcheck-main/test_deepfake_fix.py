#!/usr/bin/env python3
"""Test the deepfake endpoint to verify response structure"""
import requests
import io
from PIL import Image
import json

def test_deepfake():
    # Create a simple test image
    img = Image.new('RGB', (100, 100), color=(255, 0, 0))
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=85)
    buf.seek(0)

    print("=" * 60)
    print("Testing deepfake endpoint...")
    print("=" * 60)
    
    files = {'file': ('test.jpg', buf, 'image/jpeg')}
    try:
        r = requests.post('http://localhost:8000/api/detect-deepfake/analyze', 
                         files=files, timeout=45)
        print(f"\nStatus Code: {r.status_code}")
        
        if r.status_code == 200:
            data = r.json()
            print("\nResponse JSON:")
            print(json.dumps(data, indent=2))
            
            print("\n" + "=" * 60)
            print("Field Validation:")
            print("=" * 60)
            
            required_fields = [
                'verdict', 'verdict_label', 'gan_artifact_score',
                'face_manipulation_probability', 'ai_generation_probability',
                'image_type', 'key_evidence', 'reasoning'
            ]
            
            for field in required_fields:
                if field in data:
                    val_type = type(data[field]).__name__
                    val_display = str(data[field])[:50] + "..." if len(str(data[field])) > 50 else str(data[field])
                    status = "✓" if val_type != "NoneType" else "✗"
                    print(f"{status} {field}: {val_type} = {val_display}")
                else:
                    print(f"✗ {field}: MISSING")
            
            print("\n" + "=" * 60)
            print("Score values (should be 0-100):")
            print("=" * 60)
            print(f"gan_artifact_score: {data.get('gan_artifact_score', 'N/A')}")
            print(f"face_manipulation_probability: {data.get('face_manipulation_probability', 'N/A')}")
            print(f"ai_generation_probability: {data.get('ai_generation_probability', 'N/A')}")
        else:
            print(f"\nError Response:")
            print(r.text)
            
    except Exception as e:
        print(f"Exception occurred: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_deepfake()
