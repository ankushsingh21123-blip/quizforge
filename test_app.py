import pytest
from app import create_app

QUIZ = {"title": "Python basics", "questions": [
    {"prompt": "What is 2+2?", "choices": ["3", "4"], "answer_index": 1},
    {"prompt": "Keyword for a function?", "choices": ["def", "fun", "fn"], "answer_index": 0},
]}


@pytest.fixture
def c(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()


def mk(c, q=QUIZ):
    return c.post("/api/quizzes", json=q)


def test_health_and_page(c):
    assert c.get("/api/health").json["service"] == "quizforge"
    assert b"QuizForge" in c.get("/").data


def test_create_hides_answers(c):
    r = mk(c)
    assert r.status_code == 201
    assert "answer_index" not in r.json["questions"][0]


def test_validation(c):
    assert mk(c, {"title": "", "questions": QUIZ["questions"]}).status_code == 400
    assert mk(c, {"title": "x", "questions": []}).status_code == 400
    bad = {"title": "x", "questions": [{"prompt": "q", "choices": ["a"], "answer_index": 0}]}
    assert mk(c, bad).status_code == 400
    out = {"title": "x", "questions": [{"prompt": "q", "choices": ["a", "b"], "answer_index": 5}]}
    assert mk(c, out).status_code == 400


def test_scoring(c):
    qid = mk(c).json["id"]
    r = c.post(f"/api/quizzes/{qid}/attempts", json={"answers": [1, 0]})
    assert r.json["score"] == 2 and r.json["percent"] == 100.0
    r = c.post(f"/api/quizzes/{qid}/attempts", json={"answers": [0, 2]})
    assert r.json["score"] == 0 and r.json["percent"] == 0.0


def test_attempt_validation(c):
    qid = mk(c).json["id"]
    assert c.post(f"/api/quizzes/{qid}/attempts", json={"answers": [1]}).status_code == 400
    assert c.post(f"/api/quizzes/{qid}/attempts", json={}).status_code == 400
    assert c.post("/api/quizzes/999/attempts", json={"answers": [1, 0]}).status_code == 404


def test_stats(c):
    qid = mk(c).json["id"]
    c.post(f"/api/quizzes/{qid}/attempts", json={"answers": [1, 0]})
    c.post(f"/api/quizzes/{qid}/attempts", json={"answers": [0, 1]})
    row = [x for x in c.get("/api/quizzes").json if x["id"] == qid][0]
    assert row["attempts"] == 2 and row["average_percent"] == 50.0


def test_delete(c):
    qid = mk(c).json["id"]
    assert c.delete(f"/api/quizzes/{qid}").status_code == 200
    assert c.get(f"/api/quizzes/{qid}").status_code == 404
    assert c.delete(f"/api/quizzes/{qid}").status_code == 404
