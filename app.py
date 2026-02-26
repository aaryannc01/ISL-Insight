from flask import Flask, render_template, request, redirect
import sqlite3
from ai_engine import ai_search

app = Flask(__name__)


def connect_db():
    return sqlite3.connect("database.db")


@app.route("/")
def home():

    search = request.args.get("search")

    conn = connect_db()
    cursor = conn.cursor()

    # FETCH BASE DATA

    cursor.execute("SELECT * FROM matches")
    matches = cursor.fetchall()

    cursor.execute("SELECT * FROM players")
    players = cursor.fetchall()

    cursor.execute("SELECT * FROM highlights")
    highlights = cursor.fetchall()

    # Default final matches (before AI filtering)
    final_matches = matches.copy()

    # DASHBOARD COUNTS

    cursor.execute("SELECT COUNT(*) FROM matches")
    total_matches = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM players")
    total_players = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM highlights")
    total_highlights = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM highlights
        WHERE event_type = 'Goal'
    """)
    total_goals = cursor.fetchone()[0]

    # AI SEARCH SECTION

    if search:

        ranked_results = ai_search(search)
        ranked_ids = [int(r[0]) for r in ranked_results]

        if ranked_ids:

            # Create dictionary of all matches
            match_dict = {m[0]: m for m in matches}

            # Reorder matches based on AI ranking
            final_matches = [
                match_dict[mid]
                for mid in ranked_ids
                if mid in match_dict
            ]

        else:
            final_matches = []

    # BUILD MATCH SUMMARIES
    # (AFTER AI FILTERING)

    match_summaries = {}

    for m in final_matches:

        match_id = m[0]
        team1 = m[1]
        team2 = m[2]
        score = m[5]
        winner = m[6]

        cursor.execute("""
            SELECT title, minute, score
            FROM highlights
            WHERE match_id = ?
            ORDER BY score DESC
            LIMIT 1
        """, (match_id,))

        top = cursor.fetchone()

        if top:
            highlight_text = f"The biggest moment was '{top[0]}' in the {top[1]}th minute."
        else:
            highlight_text = "No major highlights recorded."

        summary = f"{winner} defeated {team1 if winner != team1 else team2} {score}. {highlight_text}"

        match_summaries[match_id] = summary

    conn.close()

    return render_template(
        "index.html",
        matches=final_matches,
        players=players,
        highlights=highlights,
        match_summaries=match_summaries,
        total_matches=total_matches,
        total_players=total_players,
        total_highlights=total_highlights,
        total_goals=total_goals
    )


@app.route("/add_match", methods=["POST"])
def add_match():

    data = (
        request.form["team1"],
        request.form["team2"],
        request.form["venue"],
        request.form["date"],
        request.form["score"],
        request.form["winner"],
        request.form["video_link"]
    )

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO matches
        (team1, team2, venue, date, score, winner, video_link)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/add_player", methods=["POST"])
def add_player():

    data = (
        request.form["name"],
        request.form["team"],
        request.form["position"]
    )

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO players
        (name, team, position)
        VALUES (?, ?, ?)
    """, data)

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/add_highlight", methods=["POST"])
def add_highlight():

    event = request.form["event_type"]
    minute = int(request.form["minute"])

    score = 0

    if event == "Goal":
        score += 5
    elif event == "Assist":
        score += 3
    elif event == "Red Card":
        score += 4
    elif event == "Save":
        score += 3

    if minute >= 80:
        score += 4

    data = (
        request.form["match_id"],
        minute,
        request.form["title"],
        request.form["player"],
        event,
        request.form["tags"],
        score
    )

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO highlights
        (match_id, minute, title, player, event_type, tags, score)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)