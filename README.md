# 📚 Semantic Book Recommender

A semantic, emotion-aware book recommender system using Hugging Face, LangChain, Gradio, Streamlit and Transformers, allowing you to search, explore, and recommend books based on semantic similarity, categories, and emotions in their descriptions.

---

## 🚀 Features

- Semantic search over book descriptions
- Zero-shot classification to handle distinct and missing categories (~79% accuracy on 600 Fiction/Nonfiction books)
- Emotion detection on book descriptions for flexible filtering
- Vector database (Qdrant) for fast retrieval
- Gradio interface for interactive exploration
- Streamlit Deployment 

---

## 🛠️ Tech Stack

- Python
- Hugging Face (Transformers, sentence-transformers)
- LangChain
- Qdrant Cloud
- Gradio (initial)
- Streamlit (current)

---

## ⚡ Usage [(🌐 Live Project)](https://semantic-book-recommender.streamlit.app)

1️⃣ Clone the repository:
```bash
git clone https://github.com/anushikha29/semantic-book-recommender.git
cd semantic-book-recommender
```
2️⃣ Install dependencies (Python 3.11 or newer)
```bash
pip install -r requirements.txt
```
3️⃣ Create a `.env` file with your [Qdrant](https://cloud.qdrant.io) credentials
```
QDRANT_URL=https://your-cluster-url:6333
QDRANT_API_KEY=your-api-key
```
4️⃣ Index the books (safe to run again)
```bash
python populate_qdrant.py
```

### 🔐 Configuration

Environment variables take priority over Streamlit secrets.

| Environment variable | Streamlit secret | Purpose |
|---|---|---|
| `QDRANT_URL` | `URL` in `[qdrant]` | Qdrant cluster URL |
| `QDRANT_API_KEY` | `API_KEY` in `[qdrant]` | Qdrant API key |
| `QDRANT_COLLECTION` | – | Collection name (default `semantic-book-recommender-v2`) |
| `GOOGLE_CREDENTIALS_B64` | `[google]` section | Google service account for the Fable form (optional) |

### 📺 Run Locally
Gradio:
```bash
pip install -r requirements-dev.txt
python gradio_dashboard.py
```
![image](https://github.com/user-attachments/assets/d9261f31-b704-4a14-97fb-35529b3da178)

Streamlit:
```bash
streamlit run app.py
```
![image](https://github.com/user-attachments/assets/9e6a2f34-11cd-490e-871a-f804a56efc61)

### 🧪 Test and Evaluate
```bash
pip install -r requirements-dev.txt
pytest
python evaluate.py
```
`evaluate.py` runs the queries in `data/eval_queries.csv` against your Qdrant collection and reports hit rate and MRR.

## 📁 Project Structure

| Path | Contents |
|---|---|
| `app.py`, `gradio_dashboard.py` | Streamlit and Gradio interfaces |
| `semantic_recs.py` | Search, filtering and ranking |
| `populate_qdrant.py` | Builds the Qdrant collection |
| `config.py` | Settings and secrets |
| `data/`, `notebooks/` | Datasets and the notebooks that produced them |

## 🌱 Future Improvements
✨ I plan to continue improving this project by adding personalized reading analytics, smarter emotion-based recommendations, and collaborative book club features in the future.

## 🙏 Acknowledgements
Special thanks to freeCodeCamp and the freeCodeCamp YouTube channel for their excellent and clear videos, which helped me understand and build this semantic recommender system effectively.
