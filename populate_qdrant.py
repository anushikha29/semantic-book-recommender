import pandas as pd
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models

from config import COLLECTION_NAME, get_qdrant_settings
from semantic_recs import get_embeddings, load_books


def build_text(book: pd.Series) -> str:
    return f"{book['title_and_subtitle']} by {book['authors']}. {book['description']}"


def main() -> None:
    books = load_books()
    settings = get_qdrant_settings()

    # Using the ISBN as the point ID makes repeated runs update books, not duplicate them.
    QdrantVectorStore.from_texts(
        texts=books.apply(build_text, axis=1).tolist(),
        metadatas=books[["isbn13", "simple_categories"]].to_dict("records"),
        ids=books["isbn13"].tolist(),
        embedding=get_embeddings(),
        collection_name=COLLECTION_NAME,
        timeout=120,
        **settings,
    )

    # Qdrant Cloud can reject filters on fields without a payload index.
    client = QdrantClient(timeout=120, **settings)
    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="metadata.simple_categories",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )
    print(f"Indexed {client.count(COLLECTION_NAME).count} books in '{COLLECTION_NAME}'.")


if __name__ == "__main__":
    main()
