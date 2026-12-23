import pandas as pd

from config import BASE_DIR
from semantic_recs import TONE_COLUMNS, get_categories, load_books


def test_every_category_is_available():
    assert get_categories() == [
        "All",
        "Children's Fiction",
        "Children's Nonfiction",
        "Fiction",
        "Nonfiction",
    ]


def test_juvenile_fiction_is_childrens_fiction():
    books = load_books()
    juvenile = books[books["categories"] == "Juvenile Fiction"]
    assert set(juvenile["simple_categories"]) == {"Children's Fiction"}


def test_every_tone_has_a_score_column():
    assert set(TONE_COLUMNS.values()) <= set(load_books().columns)


def test_emotion_columns_match_model_output():
    """The sentiment notebook records a surprise score of 0.7296 for the first book."""
    gilead = load_books().iloc[0]
    assert round(gilead["surprise"], 4) == 0.7296


def test_evaluation_titles_exist():
    titles = load_books()["title"]
    for expected in pd.read_csv(BASE_DIR / "data" / "eval_queries.csv")["expected_title"]:
        assert titles.str.contains(expected, regex=False).any(), expected
