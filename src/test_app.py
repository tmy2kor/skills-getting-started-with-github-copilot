import pytest
from fastapi.testclient import TestClient
from app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset participants to a known state before each test."""
    original = {name: list(data["participants"]) for name, data in activities.items()}
    yield
    for name, participants in original.items():
        activities[name]["participants"] = participants


def test_get_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "Programming Class" in data
    assert len(data) >= 9


def test_signup_success():
    response = client.post("/activities/Chess Club/signup?email=newstudent@mergington.edu")
    assert response.status_code == 200
    assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_activity_not_found():
    response = client.post("/activities/Nonexistent Activity/signup?email=x@mergington.edu")
    assert response.status_code == 404


def test_signup_already_enrolled():
    # Enroll once
    client.post("/activities/Chess Club/signup?email=dup@mergington.edu")
    # Try to enroll again
    response = client.post("/activities/Chess Club/signup?email=dup@mergington.edu")
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"].lower()


def test_signup_activity_full():
    # Fill up Math Olympiad (max 10, 1 already enrolled)
    for i in range(9):
        client.post(f"/activities/Math Olympiad/signup?email=student{i}@mergington.edu")
    # One more should fail
    response = client.post("/activities/Math Olympiad/signup?email=overflow@mergington.edu")
    assert response.status_code == 400
    assert "full" in response.json()["detail"].lower()


def test_unregister_success():
    response = client.delete("/activities/Chess Club/signup?email=michael@mergington.edu")
    assert response.status_code == 200
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]


def test_unregister_activity_not_found():
    response = client.delete("/activities/Nonexistent/signup?email=x@mergington.edu")
    assert response.status_code == 404


def test_unregister_not_enrolled():
    response = client.delete("/activities/Chess Club/signup?email=nobody@mergington.edu")
    assert response.status_code == 404
    assert "not signed up" in response.json()["detail"].lower()
