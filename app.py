"""QuizForge: full-stack quiz builder (Flask API + SQLite + single-page frontend).

Create a quiz with multiple-choice questions, take it, score it server-side and
see attempt stats. Synthetic demo only, no accounts. AI-assisted practice project.
"""
import json
import os
import sqlite3
from flask import Flask, g, jsonify, request, Response
from page import PAGE


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("QUIZFORGE_DB", "/tmp/quizforge.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
            g.db.executescript(
                "CREATE TABLE IF NOT EXISTS quizzes(id INTEGER PRIMARY KEY, title TEXT NOT NULL, questions TEXT NOT NULL);"
                "CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, quiz_id INTEGER NOT NULL, score INTEGER NOT NULL, total INTEGER NOT NULL);")
        return g.db

    @app.teardown_appcontext
    def close(_e):
        c = g.pop("db", None)
        if c is not None:
            c.close()

    def err(m, code=400):
        return jsonify({"error": m}), code

    def public(row):
        qs = json.loads(row["questions"])
        return {"id": row["id"], "title": row["title"],
                "questions": [{"prompt": q["prompt"], "choices": q["choices"]} for q in qs]}

    @app.get("/")
    def index():
        return Response(PAGE, mimetype="text/html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "quizforge"})

    @app.get("/api/quizzes")
    def list_quizzes():
        out = []
        for r in db().execute("SELECT * FROM quizzes ORDER BY id DESC"):
            q = public(r)
            stats = db().execute("SELECT COUNT(*) n, COALESCE(AVG(score*100.0/total),0) avg FROM attempts WHERE quiz_id=?", (r["id"],)).fetchone()
            q["attempts"] = stats["n"]
            q["average_percent"] = round(stats["avg"], 1)
            out.append(q)
        return jsonify(out)

    @app.post("/api/quizzes")
    def create_quiz():
        d = request.get_json(silent=True) or {}
        title = str(d.get("title", "")).strip()
        raw = d.get("questions") or []
        if not title or len(title) > 80:
            return err("title required (max 80 chars)")
        if not 1 <= len(raw) <= 10:
            return err("1 to 10 questions required")
        clean = []
        for item in raw:
            prompt = str(item.get("prompt", "")).strip()
            choices = [str(c).strip() for c in item.get("choices", []) if str(c).strip()]
            idx = item.get("answer_index")
            if not prompt or not 2 <= len(choices) <= 4:
                return err("each question needs a prompt and 2-4 choices")
            if not isinstance(idx, int) or not 0 <= idx < len(choices):
                return err("each question needs an answer_index inside the choices")
            clean.append({"prompt": prompt[:200], "choices": [c[:80] for c in choices], "answer_index": idx})
        cur = db().execute("INSERT INTO quizzes(title,questions) VALUES (?,?)", (title, json.dumps(clean)))
        db().commit()
        return jsonify(public(db().execute("SELECT * FROM quizzes WHERE id=?", (cur.lastrowid,)).fetchone())), 201

    @app.get("/api/quizzes/<int:qid>")
    def get_quiz(qid):
        r = db().execute("SELECT * FROM quizzes WHERE id=?", (qid,)).fetchone()
        return jsonify(public(r)) if r else err("not found", 404)

    @app.post("/api/quizzes/<int:qid>/attempts")
    def submit_attempt(qid):
        r = db().execute("SELECT * FROM quizzes WHERE id=?", (qid,)).fetchone()
        if not r:
            return err("not found", 404)
        answers = (request.get_json(silent=True) or {}).get("answers")
        qs = json.loads(r["questions"])
        if not isinstance(answers, list) or len(answers) != len(qs):
            return err(f"answers must list {len(qs)} choices")
        score = sum(1 for q, a in zip(qs, answers) if a == q["answer_index"])
        db().execute("INSERT INTO attempts(quiz_id,score,total) VALUES (?,?,?)", (qid, score, len(qs)))
        db().commit()
        return jsonify({"quiz_id": qid, "score": score, "total": len(qs),
                        "percent": round(100 * score / len(qs), 1)}), 201

    @app.delete("/api/quizzes/<int:qid>")
    def delete_quiz(qid):
        db().execute("DELETE FROM attempts WHERE quiz_id=?", (qid,))
        cur = db().execute("DELETE FROM quizzes WHERE id=?", (qid,))
        db().commit()
        return (jsonify({"deleted": qid}) if cur.rowcount else err("not found", 404))

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
