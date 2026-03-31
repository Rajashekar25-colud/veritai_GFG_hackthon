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

# Send to deepfake endpoint
files = {'file': ('test.png', img_bytes, 'image/png')}
url = 'http://localhost:8000/api/detect-deepfake/analyze'

try:
    resp = requests.post(url, files=files, timeout=30)
    print(f"Status: {resp.status_code}")
    result = resp.json()
    print(f"Response keys: {list(result.keys())}")
    print(f"Full response: {result}")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
