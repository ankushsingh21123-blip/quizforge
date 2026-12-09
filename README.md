# QuizForge

Full-stack quiz builder: Flask API + SQLite + single-page frontend. Create a quiz with up to 10 multiple-choice questions, take it in the browser, score it server-side and see attempt counts and average score per quiz.

AI-assisted practice project with synthetic data only. Built for a full-stack internship application.

API: `GET /api/health`, `GET/POST /api/quizzes`, `GET/DELETE /api/quizzes/<id>`, `POST /api/quizzes/<id>/attempts`.

Run tests: `pip install flask pytest && pytest -q` (7 tests).
