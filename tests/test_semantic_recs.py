import pandas as pd
import pytest
from langchain_core.documents import Document

import semantic_recs


class FakeStore:
    def __init__(self, scores):
        self.scores = scores
        self.filter = None

    def similarity_search_with_score(self, query, k, filter=None):
        self.filter = filter
        return [(Document(page_content="", metadata={"isbn13": i}), s) for i, s in self.scores]


@pytest.fixture
def store(monkeypatch):
    books = pd.DataFrame(
        {
            "isbn13": [1, 2, 3],
            "title": ["A", "B", "C"],
            "authors": ["X", "X;Y", "X;Y;Z"],
            "description": ["one", "two", "three"],
            "large_thumbnail": ["a.jpg", "b.jpg", "c.jpg"],
            "joy": [0.9, 0.1, 0.6],
        }
    )
    fake = FakeStore([(3, 0.9), (1, 0.8), (2, 0.4)])
    monkeypatch.setattr(semantic_recs, "load_books", lambda: books)
    monkeypatch.setattr(semantic_recs, "get_vector_store", lambda: fake)
    return fake


def test_results_are_ordered_by_similarity(store):
    recs = semantic_recs.retrieve_semantic_recs("query")
    assert recs["isbn13"].tolist() == [3, 1, 2]
    assert store.filter is None


def test_result_count_is_limited_to_the_best_matches(store):
    assert semantic_recs.retrieve_semantic_recs("query", final_top_k=1)["isbn13"].tolist() == [3]


def test_category_is_filtered_in_qdrant(store):
    semantic_recs.retrieve_semantic_recs("query", category="Fiction")
    condition = store.filter.must[0]
    assert condition.key == "metadata.simple_categories"
    assert condition.match.value == "Fiction"


def test_tone_drops_weak_matches_and_blends_scores(store):
    recs = semantic_recs.retrieve_semantic_recs("query", tone="Happy")
    assert recs["isbn13"].tolist() == [1, 3]


def test_blank_query_returns_no_books(store):
    assert semantic_recs.retrieve_semantic_recs("   ").empty


def test_no_matches_returns_no_books(store):
    store.scores = []
    assert semantic_recs.retrieve_semantic_recs("query", tone="Happy").empty


@pytest.mark.parametrize(
    ("authors", "expected"),
    [("X", "X"), ("X;Y", "X and Y"), ("X;Y;Z", "X, Y, and Z")],
)
def test_format_authors(authors, expected):
    assert semantic_recs.format_authors(authors) == expected
