import json
import csv

DDG_FILE = "../output/hw1.json"
GOOGLE_FILE = "../google_benchmarks/Google_Result4.json"
OUTPUT_FILE = "../output/hw1.csv"


def main():
    with open(DDG_FILE) as f:
        ddg = json.load(f)
    with open(GOOGLE_FILE) as f:
        google = json.load(f)

    rows = []

    for i, query in enumerate(ddg.keys(), 1):
        ddg_urls = ddg[query]
        google_urls = google[query]

        # Find overlapping URLs and their positions (1-indexed)
        overlap = []
        for url in ddg_urls:
            if url in google_urls:
                ddg_rank = ddg_urls.index(url) + 1
                google_rank = google_urls.index(url) + 1
                overlap.append((ddg_rank, google_rank))

        num_overlap = len(overlap)
        percent_overlap = (num_overlap / 10) * 100

        # r_s = 1 - (6 * Σd_i²) / (n(n² - 1))
        if num_overlap >= 2:
            sum_d_sq = sum((d[0] - d[1]) ** 2 for d in overlap)
            n = num_overlap
            coef = 1 - (6 * sum_d_sq) / (n * (n ** 2 - 1))
        elif num_overlap == 1:
            coef = 1 if overlap[0][0] == overlap[0][1] else 0
        else:
            coef = 0

        rows.append({
            "query_label": f"Query {i}",
            "num_overlap": num_overlap,
            "percent_overlap": percent_overlap,
            "spearman": round(coef, 4),
        })

    # Compute averages
    avg_overlap = sum(r["num_overlap"] for r in rows) / len(rows)
    avg_percent = sum(r["percent_overlap"] for r in rows) / len(rows)
    avg_spearman = sum(r["spearman"] for r in rows) / len(rows)

    with open(OUTPUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Queries", "Number of Overlapping Results", "Percent Overlap", "Spearman Coefficient"])
        for r in rows:
            writer.writerow([r["query_label"], r["num_overlap"], f"{r['percent_overlap']:.0f}%", r["spearman"]])
        writer.writerow(["Averages", round(avg_overlap, 1), f"{avg_percent:.0f}%", round(avg_spearman, 4)])

    print(f"Results written to {OUTPUT_FILE}")
    print(f"\nAverages:")
    print(f"  Overlapping results: {avg_overlap:.1f}")
    print(f"  Percent overlap:     {avg_percent:.0f}%")
    print(f"  Spearman coef:       {avg_spearman:.4f}")


if __name__ == "__main__":
    main()
