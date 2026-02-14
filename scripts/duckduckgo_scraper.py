import json
import time
import urllib.parse
from urllib.parse import quote_plus
from bs4 import BeautifulSoup
import requests
import random
#Note: Had to downgrade urllib version to 1.26.14, was not working with previous
QUERIES_FILE = "../google_benchmarks/100QueriesSet4.txt"
OUTPUT_FILE = "../output/hw1.json"
BASE_URL = "https://duckduckgo.com/html/?q="
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def load_queries(filepath):
    with open(filepath, "r") as f:
        return [line.strip() for line in f if line.strip()]

def scrape_duckduckgo(query):
    encoded_query = urllib.parse.quote_plus(query)
    url = BASE_URL + encoded_query
    response = requests.get(url, headers=HEADERS)
    print(f"\n=== DEBUG INFO ===")
    print(f"Status code: {response.status_code}")
    print(f"Content length: {len(response.content)}")
    print(f"Request headers: {dict(response.request.headers)}")
    print(f"Response headers: {dict(response.headers)}")
    print(f"\nFirst 2000 chars of HTML:")
    print(response.text[:2000])
    print(f"\n===================\n")
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    links = []
    for a_tag in soup.find_all("a", attrs={"class": "result__a"}):
        href = a_tag.get("href")
        if href:
            # DuckDuckGo HTML version sometimes wraps URLs in a redirect;
            # extract the actual URL from the uddg parameter if present
            if "uddg=" in href:
                parsed = urllib.parse.urlparse(href)
                params = urllib.parse.parse_qs(parsed.query)
                if "uddg" in params:
                    href = params["uddg"][0]
            links.append(href)
        if len(links) >= 10:
            break
    return links

def main():
    queries = load_queries(QUERIES_FILE)
    results = {}

    for i, query in enumerate(queries, 1):
        print(f"[{i}/{len(queries)}] Scraping: {query}")
        try:
            links = scrape_duckduckgo(query)
            results[query] = links
            print(f"  Found {len(links)} results")
        except Exception as e:
            print(f"  ERROR: {e}")
            results[query] = []
        # Wait random times between requests to avoid bot detection systems
        time.sleep(random.randint(10,100))

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nDone! Results saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
