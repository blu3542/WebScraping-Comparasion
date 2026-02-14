import json
import time
import urllib.parse
import random
from bs4 import BeautifulSoup
import requests
"""
This script is meant to correct the previous errors of duckduckgo_scraper.py: Including methods 
to prevent bot detection and redirect (202 HTTPS Errors) and implementing pagination for request results if the first page has less than 10
"""

OUTPUT_FILE = "../output/hw1.json"
SEARCH_URL = "https://html.duckduckgo.com/html/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Referer": "https://html.duckduckgo.com/",
}

MAX_RETRIES = 3
BASE_DELAY = 30
BACKOFF_MULTIPLIER = 2


def create_session():
    session = requests.Session()
    session.headers.update(HEADERS)
    # Visit homepage first to establish cookies/session
    session.get("https://html.duckduckgo.com/")
    return session


def extract_links(soup):
    """Extract result URLs from a DDG HTML results page."""
    links = []
    for a_tag in soup.find_all("a", attrs={"class": "result__a"}):
        href = a_tag.get("href")
        if href:
            if "uddg=" in href:
                parsed = urllib.parse.urlparse(href)
                params = urllib.parse.parse_qs(parsed.query)
                if "uddg" in params:
                    href = params["uddg"][0]
            links.append(href)
    return links


def scrape_duckduckgo(session, query):
    response = session.post(SEARCH_URL, data={"q": query})

    if response.status_code == 202:
        return None  # signal to retry

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    links = extract_links(soup)

    # If fewer than 10 results, retry on a fresh session to get different results
    if len(links) < 10:
        print(f"    Page 1 returned {len(links)} results, retrying for more...")
        time.sleep(random.randint(3, 8))
        session2 = create_session()
        r2 = session2.post(SEARCH_URL, data={"q": query})
        print(f"    Retry status: {r2.status_code}, size: {len(r2.content)}")
        if r2.status_code == 200:
            soup2 = BeautifulSoup(r2.text, "html.parser")
            retry_links = extract_links(soup2)
            print(f"    Retry found {len(retry_links)} links")
            for url in retry_links:
                if url not in links:
                    links.append(url)
                if len(links) >= 10:
                    break

    return links[:10]


def main():
    with open(OUTPUT_FILE, "r") as f:
        results = json.load(f)

    failed_queries = [q for q, links in results.items() if len(links) < 10]
    print(f"Found {len(failed_queries)} queries with fewer than 10 results to retry.\n")

    session = create_session()
    still_empty = []

    for i, query in enumerate(failed_queries, 1):
        print(f"[{i}/{len(failed_queries)}] Retrying: {query}")
        delay = BASE_DELAY
        success = False

        for attempt in range(1, MAX_RETRIES + 1):
            links = scrape_duckduckgo(session, query)

            if links is None:
                print(f"  Attempt {attempt}: got 202, recreating session and waiting {delay}s...")
                time.sleep(delay)
                session = create_session()
                delay = int(delay * BACKOFF_MULTIPLIER)
                continue

            if len(links) > 0:
                results[query] = links
                print(f"  Attempt {attempt}: found {len(links)} results")
                success = True
                break
            else:
                print(f"  Attempt {attempt}: 200 but 0 results, waiting {delay}s...")
                time.sleep(delay)
                delay = int(delay * BACKOFF_MULTIPLIER)

        if not success:
            still_empty.append(query)
            print(f"  FAILED after {MAX_RETRIES} attempts")

        # delay between queries
        time.sleep(random.randint(10, 60))

    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)

    total_empty = len([q for q, links in results.items() if len(links) == 0])
    print(f"\nDone! Results saved to {OUTPUT_FILE}")
    print(f"Recovered: {len(failed_queries) - len(still_empty)}/{len(failed_queries)}")
    print(f"Still empty: {total_empty}")

    if still_empty:
        print("\nQueries still without results:")
        for q in still_empty:
            print(f"  - {q}")


if __name__ == "__main__":
    main()
