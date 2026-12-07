from fastapi.testclient import TestClient

from src.app import app, activities


client = TestClient(app)


def test_activities_include_six_new_options():
    response = client.get("/activities")

    assert response.status_code == 200
    assert len(response.json()) == 9


def test_duplicate_signup_is_rejected():
    email = "emma@mergington.edu"

    response = client.post(
        "/activities/Programming%20Class/signup",
        params={"email": email},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up"


def test_full_activity_is_rejected():
    activity = activities["Chess Club"]
    original_participants = activity["participants"][:]
    activity["participants"] = ["student{}@mergington.edu".format(index)
                                for index in range(activity["max_participants"])]

    try:
        response = client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "new@mergington.edu"},
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Activity is full"
    finally:
        activity["participants"] = original_participants
