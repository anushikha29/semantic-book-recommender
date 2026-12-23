"""Report how often a known relevant book appears in the top results."""
import pandas as pd

from config import BASE_DIR
from semantic_recs import retrieve_semantic_recs

TOP_K = 10


def main() -> None:
    queries = pd.read_csv(BASE_DIR / "data" / "eval_queries.csv")
    reciprocal_ranks = []
    for query, expected in queries.itertuples(index=False):
        titles = retrieve_semantic_recs(query, final_top_k=TOP_K)["title"]
        rank = next((i for i, title in enumerate(titles, 1) if expected in title), None)
        reciprocal_ranks.append(1 / rank if rank else 0)
        print(f"{rank or '-':>3}  {expected}")

    hits = sum(score > 0 for score in reciprocal_ranks)
    print(f"\nHit rate@{TOP_K}: {hits}/{len(queries)}")
    print(f"MRR@{TOP_K}: {sum(reciprocal_ranks) / len(queries):.2f}")


if __name__ == "__main__":
    main()
