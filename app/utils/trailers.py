import urllib.request
import urllib.parse
import re

def get_trailer_logic(title):
    if not title: return None
    search_queries = [
        f"{title} trailer oficial español latino",
        f"{title} trailer oficial latino",
        f"{title} trailer oficial"
    ]
    
    # 1. Búsqueda directa con User-Agent
    for query in search_queries:
        try:
            query_encoded = urllib.parse.quote(query)
            html_url = f"https://www.youtube.com/results?search_query={query_encoded}"
            req = urllib.request.Request(html_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'})
            with urllib.request.urlopen(req, timeout=5) as response:
                html = response.read().decode('utf-8', errors='ignore')
                ids = re.findall(r'watch\?v=([a-zA-Z0-9_-]{11})', html)
                if ids: return f"https://www.youtube.com/watch?v={ids[0]}"
        except Exception:
            continue

    return None
