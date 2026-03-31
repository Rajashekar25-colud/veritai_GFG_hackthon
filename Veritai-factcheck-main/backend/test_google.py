import httpx, typing
from bs4 import BeautifulSoup
import urllib.parse
import warnings
warnings.filterwarnings("ignore")

def test_google():
    query = "Eiffel Tower height"
    print(f"Testing MANUAL GOOGLE (NO VERIFY) search for: {query}")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    url = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
    
    try:
        # Disable SSL verify to test if it's a cert issue
        with httpx.Client(verify=False, follow_redirects=True, timeout=15) as client:
            resp = client.get(url, headers=headers)
            print(f"Status: {resp.status_code}")
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            results = []
            # Updated selector for Google current results
            for g in soup.select('div.MjjYud'): 
                anchors = g.find_all('a')
                if anchors:
                    link = anchors[0].get('href', '')
                    title = g.find('h3')
                    if title and link:
                        results.append({
                            "title": title.get_text(),
                            "url": link
                        })
            
            if not results:
                 # Backup selector
                 for g in soup.find_all('div', class_='g'):
                     anchors = g.find_all('a')
                     if anchors:
                         results.append({"title": "Result", "url": anchors[0].get('href', '')})

            print(f"Found {len(results)} results")
            for r in results[:3]:
                print(f"- {r['title']}: {r['url']}")
            
            return results
    except Exception as e:
        print(f"Manual Search FAILED: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return []

if __name__ == "__main__":
    test_google()
