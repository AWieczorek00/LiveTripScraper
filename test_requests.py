import urllib.request
import re

url = "https://www.google.com/search?q=Evita+Elite+Grecja"
req = urllib.request.Request(
    url, 
    data=None, 
    headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'
    }
)

try:
    with urllib.request.urlopen(req) as response:
        html = response.read().decode('utf-8')
        print("HTML length:", len(html))
        
        # Test regex on html
        matches = re.findall(r'([1-5][.,]\d)(?:[^\d]+)?(\d[\d\s,.]*)\s*(?:opini|reviews)', html, re.IGNORECASE)
        print("Matches:", matches)
except Exception as e:
    print("Error:", e)
