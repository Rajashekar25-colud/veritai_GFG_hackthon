#!/usr/bin/env python3
"""Direct test of _coerce_deepfake_payload function"""
import sys
sys.path.insert(0, 'c:\\Users\\rajas\\OneDrive\\Attachments\\Desktop\\Veritai-factcheck-main\\Veritai-factcheck-main\\backend')

from services.llm import _coerce_deepfake_payload

# Test with a mock Groq response (old format)
old_format_response = '{"deepfake_probability": 0, "verdict": "Likely Authentic", "reasoning": "Test", "indicators": []}'

print("Testing coercion function:")
print("=" * 60)
print(f"Input: {old_format_response}")
print()

result = _coerce_deepfake_payload(old_format_response)
print("Output JSON:")
import json
print(json.dumps(result, indent=2))
print()

print("Field presence check:")
fields_to_check = ['verdict', 'verdict_label', 'gan_artifact_score', 
                   'face_manipulation_probability', 'ai_generation_probability',
                   'image_type', 'key_evidence', 'reasoning']

for field in fields_to_check:
    present = "YES" if field in result else "NO"
    print(f"  {field}: {present}")
