# ISL Insight ⚽  
### AI-Powered Football Metadata & Content Discovery Engine

ISL Insight is a full-stack football content management and search system inspired by OTT platforms like Sony LIV and Hotstar.

It structures match data, highlights, and player events into a searchable metadata layer and uses AI-powered semantic search to intelligently rank results.

---

## 🔥 Features

- 📊 Structured Metadata Engine (Matches, Players, Highlights)
- 🤖 AI-Based Semantic Search (TF-IDF + Cosine Similarity)
- 🧠 Hybrid Ranking Logic (ML + Football Event Scoring)
- 🎯 Highlight Scoring Algorithm (Goal, Assist, Cards, Late Impact Boost)
- 🎥 Embedded YouTube Highlight Links
- 📝 Dynamic Match Summaries
- ⚡ Full-Stack Flask Web Application

---

## 🛠 Tech Stack

- Python
- Flask
- SQLite
- Scikit-Learn
- NLTK
- HTML / CSS
- Joblib

---

## 🧠 How It Works

1. Match, player, and highlight data are stored in a relational SQLite database.
2. Metadata text is preprocessed using NLP techniques:
   - Tokenization
   - Stopword Removal
   - Lemmatization
3. TF-IDF Vectorization converts metadata into numerical feature vectors.
4. Cosine similarity ranks matches based on user search intent.
5. A hybrid scoring layer boosts results using football-specific logic.

---

## 📸 Sample Use Cases

- Search: `maclaren goal`
- Search: `thriller comeback`
- Search: `yellow card`

Results are ranked based on semantic relevance and football event importance.

---

## 🚀 Installation & Run Locally

```bash

cd ISL-Insight
pip install -r requirements.txt
python train_model.py
python app.py