from PIL import Image, ImageDraw
import requests
from io import BytesIO

# Create a simple test image (200x200 red square)
img = Image.new('RGB', (200, 200), color='red')
draw = ImageDraw.Draw(img)
draw.rectangle([50, 50, 150, 150], fill='blue')

# Save to bytes
img_bytes = BytesIO()
img.save(img_bytes, format='PNG')
img_bytes.seek(0)

# Send to deepfake endpoint with longer timeout
files = {'file': ('test.png', img_bytes, 'image/png')}
url = 'http://localhost:8000/api/detect-deepfake/analyze'

try:
    print("Sending deepfake request (120s timeout)...")
    resp = requests.post(url, files=files, timeout=120)
    print(f"Status: {resp.status_code}")
    result = resp.json()
    print(f"Response keys: {list(result.keys())}")
    print(f"\nVERDICT: {result.get('verdict')}")
    print(f"LABEL: {result.get('verdict_label')}")
    print(f"GAN score: {result.get('gan_artifact_score')}")
    print(f"Face manip: {result.get('face_manipulation_probability')}")
    print(f"AI gen: {result.get('ai_generation_probability')}")
    print(f"\nFull response:\n{result}")
except requests.exceptions.Timeout:
    print("ERROR: Request timed out after 120 seconds")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
