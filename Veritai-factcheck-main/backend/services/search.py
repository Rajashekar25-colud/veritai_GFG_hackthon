import requests, os, socket
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
import urllib3.util.connection as connection

# Force IPv4 lookups on Windows via socket.getaddrinfo.
if not hasattr(socket, "_veritai_original_getaddrinfo"):
    socket._veritai_original_getaddrinfo = socket.getaddrinfo

def _ipv4_getaddrinfo(*args, **kwargs):
    responses = socket._veritai_original_getaddrinfo(*args, **kwargs)
    ipv4_only = [r for r in responses if r[0] == socket.AF_INET]
    return ipv4_only or responses

socket.getaddrinfo = _ipv4_getaddrinfo

def _credibility(url: str) -> int:
    """Score the credibility of a URL."""
    high = ["wikipedia.org", "nasa.gov", "bbc.com", "reuters.com", "britannica.com", "nature.com", "science.org", "nih.gov", "who.int"]
    low = ["facebook.com", "twitter.com", "reddit.com", "tiktok.com", "weibo.com", "zhihu.com"]
    if any(h in url.lower() for h in high): return 100
    if any(l in url.lower() for l in low): return 30
    return 70

def _google_fallback(query: str, max_results: int) -> list[dict]:
    """Fallback scraper using requests + Google (Force IPv4 & English)."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"}
    
    # Strictly force English and Scientific results
    url = f"https://www.google.com/search?q={quote_plus(query)}&hl=en&lr=lang_en&gl=us&num=10"
    
    try:
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code != 200: return []
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        results = []
        
        # Capture specialized Google result blocks
        for g in soup.select('div.g, div.tF2Cxc, div.MjjYud'):
            link_tag = g.find('a')
            title_tag = g.find('h3')
            snippet_tag = g.select_one('div.VwiC3b, div.kb098d, span.st')
            
            if link_tag and title_tag:
                url = link_tag.get('href', '')
                if '/url?q=' in url:
                    url = url.split('/url?q=')[1].split('&')[0]
                
                if url.startswith('http') and 'google.com' not in url:
                    content = snippet_tag.get_text() if snippet_tag else "Click link to view evidence."
                    # Avoid dictionary results for biological queries
                    if "usage" in content.lower() and "human" in query.lower(): continue

                    results.append({
                        "title": title_tag.get_text(),
                        "snippet": content,
                        "url": url,
                        "credibility": _credibility(url)
                    })
            if len(results) >= max_results: break
        return results
    except Exception as e:
        print(f"Scraper Error: {e}")
        return []

def _wikipedia_fallback(query: str, max_results: int) -> list[dict]:
    """Fallback using Wikipedia's search API for high-quality factual sources."""
    try:
        headers = {
            "User-Agent": "VeritAI-FactCheck/1.0 (https://localhost; contact: local-dev)",
        }
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "utf8": 1,
            "srlimit": max_results,
        }
        resp = requests.get("https://en.wikipedia.org/w/api.php", params=params, headers=headers, timeout=12)
        if resp.status_code != 200:
            return []
        data = resp.json()
        out = []
        for item in data.get("query", {}).get("search", []):
            title = item.get("title", "")
            snippet = BeautifulSoup(item.get("snippet", ""), "html.parser").get_text(" ")
            if not title:
                continue
            out.append(
                {
                    "title": title,
                    "url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                    "snippet": snippet or "Wikipedia summary match",
                    "credibility": 100,
                }
            )
        return out
    except Exception as e:
        print(f"Wikipedia fallback error: {e}")
        return []

def _tavily_search(query: str, max_results: int) -> list[dict]:
    """Tavily Search API."""
    key = os.getenv("TAVILY_API_KEY")
    if not key: return []
    try:
        payload = {
            "api_key": key,
            "query": query,
            "search_depth": "advanced",
            "include_domains": ["wikipedia.org", "britannica.com", "nasa.gov", "bbc.com", "nature.com"],
            "max_results": max_results,
        }
        resp = requests.post("https://api.tavily.com/search", json=payload, timeout=12)
        if resp.status_code == 200:
            data = resp.json()
            return [{"title": r['title'], "url": r['url'], "snippet": r['content'], "credibility": 100} for r in data.get('results', [])]
    except: pass
    return []

def _ddg_fallback(query: str, max_results: int) -> list[dict]:
    """DuckDuckGo Fallback."""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            res = list(ddgs.text(query, region='wt-wt', max_results=max_results))
            return [{"title": r['title'], "url": r['href'], "snippet": r['body'], "credibility": 70} for r in res]
    except: return []

async def search_web(query: str, max_results: int = 3) -> list[dict]:
    """Hierarchical Search: Tavily -> Google -> DuckDuckGo -> Wikipedia."""
    import asyncio
    
    # 1. Try Tavily (Best)
    results = await asyncio.get_event_loop().run_in_executor(None, _tavily_search, query, max_results)
    if results: return results
    
    # 2. Try Google
    results = await asyncio.get_event_loop().run_in_executor(None, _google_fallback, query, max_results)
    if results: return results
    
    # 3. Try DuckDuckGo
    results = await asyncio.get_event_loop().run_in_executor(None, _ddg_fallback, query, max_results)
    if results:
        return results

    # 4. Try Wikipedia API fallback
    return await asyncio.get_event_loop().run_in_executor(None, _wikipedia_fallback, query, max_results)
