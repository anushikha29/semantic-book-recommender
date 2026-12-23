from functools import lru_cache

import pandas as pd
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import models

from config import (
    BOOKS_PATH,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    NO_COVER_PATH,
    get_qdrant_settings,
)

TONE_COLUMNS = {
    "Happy": "joy",
    "Surprising": "surprise",
    "Angry": "anger",
    "Suspenseful": "fear",
    "Sad": "sadness",
    "Disturbing": "disgust",
}
TONES = ["All", *TONE_COLUMNS]

MIN_TONE_SCORE = 0.5
TONE_WEIGHT = 0.5


@lru_cache(maxsize=1)
def load_books() -> pd.DataFrame:
    books = pd.read_csv(BOOKS_PATH)
    books["authors"] = books["authors"].fillna("Unknown author")
    books["large_thumbnail"] = (books["thumbnail"] + "&fife=w800").fillna(str(NO_COVER_PATH))
    return books


@lru_cache(maxsize=1)
def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


@lru_cache(maxsize=1)
def get_vector_store() -> QdrantVectorStore:
    return QdrantVectorStore.from_existing_collection(
        collection_name=COLLECTION_NAME,
        embedding=get_embeddings(),
        timeout=30,
        **get_qdrant_settings(),
    )


def get_categories() -> list[str]:
    return ["All", *sorted(load_books()["simple_categories"].unique())]


def retrieve_semantic_recs(
    query: str,
    category: str = "All",
    tone: str = "All",
    initial_top_k: int = 150,
    final_top_k: int = 50,
) -> pd.DataFrame:
    """Return the best matching books, most relevant first.

    The category is filtered inside Qdrant. A tone keeps only books that express
    it clearly, then ranks them by a blend of similarity and tone strength.
    """
    books = load_books()
    if not query.strip():
        return books.head(0)

    category_filter = None
    if category != "All":
        category_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="metadata.simple_categories",
                    match=models.MatchValue(value=category),
                )
            ]
        )

    matches = get_vector_store().similarity_search_with_score(
        query, k=initial_top_k, filter=category_filter
    )
    scores = pd.DataFrame(
        [(doc.metadata["isbn13"], score) for doc, score in matches],
        columns=["isbn13", "similarity"],
    ).astype({"isbn13": "int64", "similarity": "float64"})
    recs = scores.merge(books, on="isbn13")

    rank = recs["similarity"]
    if tone != "All":
        tone_score = recs[TONE_COLUMNS[tone]]
        spread = rank.max() - rank.min()
        relevance = (rank - rank.min()) / spread if spread else 1.0
        rank = (1 - TONE_WEIGHT) * relevance + TONE_WEIGHT * tone_score
        recs = recs[tone_score >= MIN_TONE_SCORE]

    order = rank.loc[recs.index].sort_values(ascending=False, kind="stable").index
    return recs.loc[order].head(final_top_k).reset_index(drop=True)


def format_authors(authors: str) -> str:
    names = authors.split(";")
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return " and ".join(names)
    return f"{', '.join(names[:-1])}, and {names[-1]}"


def recommend_books(query: str, category: str, tone: str) -> list[tuple[str, str]]:
    """Return (cover, caption) pairs for the Gradio gallery."""
    results = []
    for _, row in retrieve_semantic_recs(query, category, tone).iterrows():
        summary = " ".join(row["description"].split()[:30])
        caption = f"{row['title']} by {format_authors(row['authors'])}: {summary}..."
        results.append((row["large_thumbnail"], caption))
    return results
