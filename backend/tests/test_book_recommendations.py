import pytest
from fastapi.testclient import TestClient
from backend.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_get_supported_courses(client):
    response = client.get("/api/books/courses")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 10
    course_names = [c["name"] for c in data["courses"]]
    assert "BSc Computer Science and Data Analytics (CSDA)" in course_names
    assert "BSc Artificial Intelligence and Cyber Security (AICS)" in course_names
    assert "Bachelor of Business Administration (BBA)" in course_names

def test_recommend_books_alias_post(client):
    response = client.post("/api/books/recommend", json={"course": "CSDA"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "CSDA" in data["course"]
    assert len(data["data"]) >= 3
    for book in data["data"]:
        assert "title" in book and book["title"]
        assert "author" in book and book["author"]
        assert "justification_for_course" in book and book["justification_for_course"]
        assert "difficulty_level" in book

def test_recommend_books_typo_get(client):
    response = client.get("/api/books/recommend", params={"course": "bchelor of busines admin"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "Bachelor of Business Administration (BBA)" == data["course"]
    assert len(data["data"]) >= 3

def test_recommend_books_unsupported_course(client):
    response = client.post("/api/books/recommend", json={"course": "MBBS Medicine"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "error"
    assert "not an active program" in data["message"]
    assert data["supported_programs"] is not None
