import joblib
import re
import nltk
import numpy as np

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.metrics.pairwise import cosine_similarity


# =========================
# LOAD TRAINED MODEL FILES
# =========================

vectorizer = joblib.load("model/vectorizer.pkl")
match_vectors = joblib.load("model/match_vectors.pkl")
match_ids = joblib.load("model/match_ids.pkl")


stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()


# =========================
# CLEAN USER QUERY
# =========================

def clean_query(text):

    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    words = nltk.word_tokenize(text)

    cleaned = []

    for w in words:
        if w not in stop_words and len(w) > 2:
            cleaned.append(lemmatizer.lemmatize(w))

    return " ".join(cleaned)


# =========================
# HYBRID AI SEARCH ENGINE
# =========================

def ai_search(query, top_k=10):

    cleaned = clean_query(query)

    if not cleaned.strip():
        return []

    query_vector = vectorizer.transform([cleaned])

    similarity_scores = cosine_similarity(query_vector, match_vectors)[0]

    results = []

    query_lower = query.lower()

    for i, sim in enumerate(similarity_scores):

        match_id = match_ids[i]

        # ----------------------
        # BASE ML SCORE (60%)
        # ----------------------
        final_score = float(sim) * 0.6

        # ----------------------
        # FOOTBALL INTENT BOOSTS
        # ----------------------

        if "goal" in query_lower:
            final_score += 0.25

        if "assist" in query_lower:
            final_score += 0.20

        if "red" in query_lower or "card" in query_lower:
            final_score += 0.15

        if "save" in query_lower:
            final_score += 0.15

        if "thriller" in query_lower or "comeback" in query_lower:
            final_score += 0.20

        # ----------------------
        # STRONG MATCH BONUS
        # ----------------------

        if sim > 0.35:
            final_score += 0.15

        # ----------------------
        # PENALIZE VERY LOW SIMILARITY
        # ----------------------

        if sim < 0.05:
            final_score -= 0.2

        results.append((match_id, final_score))

    # Sort by final hybrid score
    results.sort(key=lambda x: x[1], reverse=True)

    # Remove negative score results
    results = [r for r in results if r[1] > 0]

    return results[:top_k]


# =========================
# LOCAL TESTING
# =========================

if __name__ == "__main__":

    while True:

        q = input("Search: ")

        if q == "exit":
            break

        results = ai_search(q)

        print("Ranked Results:", results)