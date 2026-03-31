"""URL detection, safety checking, and article scraping"""
import re
import asyncio
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from typing import Dict, Any, Tuple

# Suspicious TLDs commonly used for phishing/malicious sites
SUSPICIOUS_TLDS = {
    '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', 
    '.click', '.download', '.loan', '.review', '.science',
    '.free', '.stream', '.space', '.website', '.online'
}

# Malicious keyword patterns often found in phishing URLs
MALICIOUS_PATTERNS = {
    'free-money', 'win-prize', 'claim-reward', 'verify-account',
    'confirm-identity', 'update-payment', 'suspended', 'urgent',
    'click-here', 'act-now', 'limited-time', 'unauthorized-access'
}

# Trusted domains that bypass most safety checks
TRUSTED_DOMAINS = {
    'gov.in', 'gov.uk', 'gov.us', 'gov.au', 'gov.ca',
    '.edu', '.ac.uk', '.ac.in',
    'bbc.com', 'bbc.co.uk', 'reuters.com', 'wikipedia.org',
    'apnews.com', 'theguardian.com', 'nytimes.com', 'bbc.com',
    'telangana.gov.in', 'india.gov.in', 'worldbank.org',
    'un.org', 'nato.int'
}

def is_url(text: str) -> bool:
    """Check if text is a URL"""
    return bool(re.match(r'^https?://', text.strip()))

def check_site_safety(url: str) -> Dict[str, Any]:
    """
    Check URL for safety risks (malicious patterns, suspicious TLDs, etc)
    Returns: { is_safe, risk_level, risk_reasons, domain, message }
    """
    risk_reasons = []
    risk_level = "safe"
    domain = ""
    
    try:
        parsed = urlparse(url)
        domain = parsed.hostname or parsed.netloc
        
        if not domain:
            return {
                "is_safe": False,
                "risk_level": "high",
                "risk_reasons": ["Invalid or malformed URL"],
                "domain": url
            }
        
        # Check against trusted domains (whitelist)
        for trusted in TRUSTED_DOMAINS:
            if domain.endswith(trusted.lstrip('.')):
                return {
                    "is_safe": True,
                    "risk_level": "safe",
                    "risk_reasons": [],
                    "domain": domain,
                    "message": "✓ Verified government or trusted domain"
                }
        
        # Check for suspicious TLDs
        for tld in SUSPICIOUS_TLDS:
            if domain.endswith(tld):
                risk_reasons.append("⚠ Suspicious top-level domain (.tk, .ml, etc.)")
                risk_level = "medium"
                break
        
        # Check for malicious patterns in URL
        url_lower = url.lower()
        for pattern in MALICIOUS_PATTERNS:
            if pattern in url_lower:
                risk_reasons.append(f"⚠ URL contains suspicious keyword: '{pattern}'")
                risk_level = "high"
                break
        
        # Check for raw IP address instead of domain
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if re.match(ip_pattern, domain):
            risk_reasons.append("⚠ URL uses raw IP address instead of domain name (common in phishing)")
            risk_level = "high"
        
        # Check for excessive subdomains (phishing pattern)
        subdomain_count = domain.count('.')
        if subdomain_count > 4:
            risk_reasons.append(f"⚠ Excessive subdomains ({subdomain_count} dots) - possible phishing")
            risk_level = "medium"
        
        # Check for suspicious URL encoding
        if '%' in url and not re.match(r'%[0-9A-Fa-f]{2}', url):
            risk_reasons.append("⚠ Suspicious or invalid URL encoding")
            risk_level = "medium"
        
        return {
            "is_safe": risk_level not in ("high", "dangerous"),
            "risk_level": risk_level if risk_reasons else "safe",
            "risk_reasons": risk_reasons,
            "domain": domain
        }
    
    except Exception as e:
        return {
            "is_safe": False,
            "risk_level": "high",
            "risk_reasons": [f"Error parsing URL: {str(e)}"],
            "domain": url
        }

def scrape_article(url: str) -> Dict[str, Any]:
    """
    Scrape article text from URL
    Returns: { success, title, text, url, error }
    """
    try:
        # Fetch HTML with timeout
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:100.0) Gecko/20100101 Firefox/100.0',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': 'https://www.google.com/'
        }
        
        response = requests.get(
            url,
            headers=headers,
            timeout=15,
            allow_redirects=True,
            verify=True
        )
        response.raise_for_status()
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Only remove actual script/style/noscript tags, be conservative
        for tag in soup.find_all(['script', 'style', 'noscript']):
            tag.decompose()
        
        # Extract title
        title = ""
        h1 = soup.find('h1')
        if h1:
            title = h1.get_text(strip=True)
        if not title:
            title_tag = soup.find('title')
            if title_tag:
                title = title_tag.get_text(strip=True).split('|')[0].split('-')[0].strip()
        if not title:
            og_title = soup.find('meta', property='og:title')
            if og_title:
                title = og_title.get('content', '')
        
        # Extract text using multiple strategies
        text = ""
        
        # Strategy 1: Look for main article content areas
        main_selectors = [
            '.mw-parser-output',  # Wikipedia
            'article', 
            '[role="main"]',
            'main',
            '.post-content',
            '.entry-content',
            '.article-body',
            '.content'
        ]
        
        for selector in main_selectors:
            try:
                elements = soup.select(selector)
                if elements:
                    for elem in elements:
                        extracted = elem.get_text(separator=' ', strip=True)
                        if len(extracted) > 300:
                            text = extracted
                            break
                if len(text) > 300:
                    break
            except:
                pass
        
        # Strategy 2: Collect all paragraphs if main extraction didn't work well
        if len(text) < 300:
            ps = soup.find_all('p', limit=100)
            if ps:
                p_text = ' '.join([p.get_text(strip=True) for p in ps])
                if len(p_text) > len(text):
                    text = p_text
        
        # Strategy 3: Fallback to all text with more conservative extraction
        if len(text) < 300:
            # Get main body only, skip navigation/footer
            body = soup.find('body')
            if body:
                # Remove nav/footer/aside which are likely navigation
                for tag in body.find_all(['nav', 'footer', 'aside', '.sidebar', '.navigation']):
                    if tag:
                        tag.decompose()
                text = body.get_text(separator=' ', strip=True)
        
        # Clean whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove common boilerplate patterns
        text = re.sub(r'Jump to content.*?Main menu', '', text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r'Search.*?Search Appearance', '', text, flags=re.IGNORECASE | re.DOTALL)
        
        # Re-clean after pattern removal
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Truncate to max 5000 chars
        if len(text) > 5000:
            text = text[:5000] + "..."
        
        # Combine title and text
        full_text = text
        if title:
            full_text = f"{title}\n\n{text}"
        
        # Ensure we have reasonable content
        if not full_text.strip() or len(text) < 200:
            return {
                "success": False,
                "error": "Could not extract sufficient article text from URL",
                "text": "",
                "title": title,
                "url": url
            }
        
        return {
            "success": True,
            "title": title,
            "text": full_text,
            "url": url
        }
    
    except requests.Timeout:
        return {
            "success": False,
            "error": "Request timeout - URL took too long to respond",
            "text": "",
            "url": url
        }
    except requests.ConnectionError:
        return {
            "success": False,
            "error": "Connection failed - could not reach the URL",
            "text": "",
            "url": url
        }
    except requests.HTTPError as e:
        error_msg = f"HTTP {e.response.status_code} - "
        if e.response.status_code == 403:
            error_msg += "Access forbidden (site blocked this request)"
        elif e.response.status_code == 404:
            error_msg += "Page not found"
        elif e.response.status_code >= 500:
            error_msg += "Server error"
        else:
            error_msg += str(e)
        
        return {
            "success": False,
            "error": error_msg,
            "text": "",
            "url": url
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error scraping URL: {str(e)}",
            "text": "",
            "url": url
        }
