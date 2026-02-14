# CS 572 - Homework 1: Search Engine Comparison

Compares DuckDuckGo search results against a Google reference dataset for 100 queries. Measures URL overlap and rank correlation using the Spearman coefficient.

## Project Structure

```
CS_572_HW1/
├── scripts/
│   ├── duckduckgo_scraper.py   # Scrapes DuckDuckGo HTML results for 100 queries
│   ├── retry.py                # Retries failed/incomplete queries with bot detection handling
│   └── compute_stats.py        # Computes overlap and Spearman correlation vs Google
├── google_benchmarks/
│   ├── 100QueriesSet4.txt      # 100 search queries (one per line)
│   └── Google_Result4.json     # Reference Google results (top 10 URLs per query)
├── output/
│   ├── hw1.json                # DuckDuckGo scraping results
│   └── hw1.csv                 # Comparison statistics (overlap, Spearman coefficient)
└── logs/
    └── scraper_output.log      # Debug output from scraper runs
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install requests beautifulsoup4 scipy
```

## Usage

All scripts should be run from the `scripts/` directory:

```bash
cd scripts
```

### 1. Scrape DuckDuckGo

```bash
python duckduckgo_scraper.py
```

Scrapes the top 10 DuckDuckGo results for each query in `100QueriesSet4.txt`. Includes random delays (10-100s) between requests to avoid bot detection. Results are saved to `output/hw1.json`.

### 2. Retry failed queries

```bash
python retry.py
```

Retries any queries that returned fewer than 10 results. Uses POST requests with session management to work around DuckDuckGo's bot detection (202 responses). Includes exponential backoff on failures.

### 3. Compute statistics

```bash
python compute_stats.py
```

Compares DuckDuckGo results against the Google reference dataset and outputs `output/hw1.csv` with:
- Number of overlapping URLs per query
- Percent overlap
- Spearman rank correlation coefficient: `r_s = 1 - (6 * Σd_i²) / (n(n² - 1))`

Special cases for the Spearman coefficient:
- `n = 1`: rho = 1 if ranks match, 0 otherwise
- `n = 0`: rho = 0
