import requests
from bs4 import BeautifulSoup
import urllib.parse

def test_google():
    query = "Eiffel Tower"
    print(f"Testing SIMPLE GOOGLE search for: {query}")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    url = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
    
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        print(f"Status: {resp.status_code}")
        print(f"Content Length: {len(resp.text)}")
        
        # Print a snippet of the HTML to see selectors
        print(f"HTML Preview: {resp.text[:500]}...")
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Try finding ANY links
        links = soup.find_all('a')
        print(f"Total links found: {len(links)}")
        
        # Try finding results with various selectors
        results = soup.select('div.g')
        print(f"Selector 'div.g' found: {len(results)}")
        
        if not results:
            # Fallback to older class names or broad patterns
            results = soup.select('a h3')
            print(f"Selector 'a h3' found: {len(results)}")

        return results
    except Exception as e:
        print(f"Search FAILED: {str(e)}")
        return []

if __name__ == "__main__":
    test_google()
