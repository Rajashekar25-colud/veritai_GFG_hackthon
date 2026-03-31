import requests
from bs4 import BeautifulSoup
import re

url = 'https://en.wikipedia.org/wiki/Artificial_intelligence'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:100.0) Gecko/20100101 Firefox/100.0',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Referer': 'https://www.google.com/'
}

resp = requests.get(url, headers=headers, timeout=10)
soup = BeautifulSoup(resp.content, 'html.parser')

# Only remove script/style/noscript
for tag in soup.find_all(['script', 'style', 'noscript']):
    tag.decompose()

text = ""

# Strategy 1: selectors
selectors = ['.mw-parser-output', 'article', '[role="main"]', 'main']
for selector in selectors:
    try:
        elements = soup.select(selector)
        if elements:
            for elem in elements:
                extracted = elem.get_text(separator=' ', strip=True)
                print(f"Selector '{selector}': {len(extracted)} chars")
                if len(extracted) > 300:
                    text = extracted
                    break
        if len(text) > 300:
            print(f"-> Using selector '{selector}'")
            break
    except:
        pass

# Strategy 2: paragraphs
if len(text) < 300:
    ps = soup.find_all('p', limit=100)
    print(f"Found {len(ps)} paragraphs")
    if ps:
        p_text = ' '.join([p.get_text(strip=True) for p in ps])
        print(f"Strategy 2 (paragraphs): {len(p_text)} chars")
        if len(p_text) > len(text):
            text = p_text
            print(f"-> Using strategy 2 (paragraphs)")

# Strategy 3: body text
if len(text) < 300:
    body = soup.find('body')
    if body:
        for tag in body.find_all(['nav', 'footer', 'aside']):
            if tag:
                tag.decompose()
        text = body.get_text(separator=' ', strip=True)
        print(f"Strategy 3 (body): {len(text)} chars")
        print(f"-> Using strategy 3 (body)")

text = re.sub(r'\s+', ' ', text).strip()
print(f"\nFinal text: {len(text)} chars")
print(f"First 300: {text[:300]}")
