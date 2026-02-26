import sqlite3
import pandas as pd
import re
import nltk
import joblib
import os

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def connect_db():
    return sqlite3.connect("database.db")


def fetch_data():

    conn = connect_db()

    matches = pd.read_sql_query("SELECT * FROM matches", conn)
    highlights = pd.read_sql_query("SELECT * FROM highlights", conn)
    players = pd.read_sql_query("SELECT * FROM players", conn)

    conn.close()

    return matches, highlights, players


def clean_text(text):

    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    words = nltk.word_tokenize(text)

    stop_words = set(stopwords.words("english"))
    lemmatizer = WordNetLemmatizer()

    cleaned = []

    for w in words:
        if w not in stop_words and len(w) > 2:
            cleaned.append(lemmatizer.lemmatize(w))

    return " ".join(cleaned)


def build_corpus(matches, highlights, players):

    corpus = []
    match_ids = []

    for _, match in matches.iterrows():

        mid = match["id"]

        text_parts = []

        text_parts.append(str(match["team1"]))
        text_parts.append(str(match["team2"]))
        text_parts.append(str(match["score"]))
        text_parts.append(str(match["winner"]))

        h_data = highlights[highlights["match_id"] == mid]

        for _, h in h_data.iterrows():

            text_parts.append(str(h["title"]))
            text_parts.append(str(h["player"]))
            text_parts.append(str(h["event_type"]))
            text_parts.append(str(h["tags"]))

        for _, p in players.iterrows():

            if p["team"] in [match["team1"], match["team2"]]:
                text_parts.append(str(p["name"]))
                text_parts.append(str(p["position"]))

        full_text = " ".join(text_parts)

        cleaned_text = clean_text(full_text)

        corpus.append(cleaned_text)
        match_ids.append(mid)

    return corpus, match_ids


def train_and_save_model(corpus, match_ids):

    print("Training TF-IDF model...")

    vectorizer = TfidfVectorizer()
    match_vectors = vectorizer.fit_transform(corpus)

    similarity_matrix = cosine_similarity(match_vectors)

    if not os.path.exists("model"):
        os.makedirs("model")

    joblib.dump(vectorizer, "model/vectorizer.pkl")
    joblib.dump(match_vectors, "model/match_vectors.pkl")
    joblib.dump(similarity_matrix, "model/similarity_matrix.pkl")
    joblib.dump(match_ids, "model/match_ids.pkl")

    print("Model training complete.")
    print("Model saved successfully.")


if __name__ == "__main__":

    matches, highlights, players = fetch_data()

    corpus, match_ids = build_corpus(matches, highlights, players)

    print("Total Documents:", len(corpus))

    train_and_save_model(corpus, match_ids)