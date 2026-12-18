"""End-to-end tests for the REST API (app/main.py)."""

import pytest
from fastapi.testclient import TestClient

from app.main import app, store

client = TestClient(app)


@pytest.fixture(autouse=True)
def empty_store():
    # Runs before every test, so tests never see each other's briefs.
    store.clear()


# --- POST /generate-brief: success -----------------------------------------

def test_generate_brief_returns_relevant_brief():
    # The assignment's own example for this endpoint.
    response = client.post("/generate-brief", json={"theme": "rescue", "difficulty": 2})
    assert response.status_code == 200
    body = response.json()
    assert body["theme"] == "rescue"
    assert body["difficulty"] == 2
    assert "locate and recover the stranded crew" in body["brief"]
    assert "level 2 challenges" in body["brief"]


def test_theme_is_normalised():
    response = client.post("/generate-brief", json={"theme": "  RESCUE ", "difficulty": 1})
    assert response.status_code == 200
    assert response.json()["theme"] == "rescue"


# --- POST /generate-brief: validation errors (400) --------------------------

def test_invalid_theme_and_difficulty_returns_400():
    # The assignment's own example for validation.
    response = client.post("/generate-brief", json={"theme": "unknown", "difficulty": 6})
    assert response.status_code == 400
    assert "error" in response.json()


@pytest.mark.parametrize("difficulty", [0, 6, -3])
def test_difficulty_out_of_range_returns_400(difficulty):
    response = client.post("/generate-brief", json={"theme": "exploration", "difficulty": difficulty})
    assert response.status_code == 400
    assert "between 1 and 5" in response.json()["error"]


@pytest.mark.parametrize("difficulty", ["abc", 2.5, True, [3]])
def test_non_integer_difficulty_returns_400(difficulty):
    response = client.post("/generate-brief", json={"theme": "exploration", "difficulty": difficulty})
    assert response.status_code == 400


# --- POST /generate-brief: edge cases ---------------------------------------

def test_empty_fields_return_400_with_required_message():
    # The assignment's own example for empty input.
    response = client.post("/generate-brief", json={"theme": "", "difficulty": ""})
    assert response.status_code == 400
    assert "required" in response.json()["error"]


@pytest.mark.parametrize(
    "payload",
    [{}, {"theme": "rescue"}, {"difficulty": 3}, {"theme": None, "difficulty": None}, {"theme": "   ", "difficulty": 2}],
)
def test_missing_or_blank_fields_return_400(payload):
    response = client.post("/generate-brief", json=payload)
    assert response.status_code == 400
    assert "required" in response.json()["error"]


def test_malformed_json_returns_400_not_a_crash():
    response = client.post(
        "/generate-brief", content="{not valid json", headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400
    assert "error" in response.json()


def test_json_that_is_not_an_object_returns_400():
    response = client.post("/generate-brief", json=[1, 2, 3])
    assert response.status_code == 400


# --- GET /last-briefs --------------------------------------------------------

def test_last_briefs_is_empty_at_start():
    response = client.get("/last-briefs")
    assert response.status_code == 200
    assert response.json() == []


def test_last_briefs_returns_the_last_5_newest_first():
    generated = []
    for _ in range(7):
        response = client.post("/generate-brief", json={"theme": "research", "difficulty": 4})
        generated.append(response.json()["brief"])

    response = client.get("/last-briefs")
    assert response.status_code == 200
    # Only 5 are kept, and the newest brief is first.
    assert response.json() == list(reversed(generated[-5:]))


def test_invalid_requests_are_not_stored():
    client.post("/generate-brief", json={"theme": "unknown", "difficulty": 6})
    client.post("/generate-brief", json={"theme": "", "difficulty": ""})
    assert client.get("/last-briefs").json() == []