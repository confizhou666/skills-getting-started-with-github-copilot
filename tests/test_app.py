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


def test_student_can_sign_up():
    email = "newstudent@mergington.edu"

    try:
        response = client.post(
            "/activities/Chess%20Club/signup",
            params={"email": email},
        )

        assert response.status_code == 200
        assert response.json()["message"] == f"Signed up {email} for Chess Club"
        assert email in activities["Chess Club"]["participants"]
    finally:
        if email in activities["Chess Club"]["participants"]:
            activities["Chess Club"]["participants"].remove(email)


def test_signup_for_unknown_activity_returns_not_found():
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "newstudent@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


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


def test_participant_can_be_removed():
    email = "michael@mergington.edu"
    participants = activities["Chess Club"]["participants"][:]

    try:
        response = client.delete(
            "/activities/Chess%20Club/participants",
            params={"email": email},
        )

        assert response.status_code == 200
        assert email not in activities["Chess Club"]["participants"]
    finally:
        activities["Chess Club"]["participants"] = participants


def test_removing_unknown_participant_returns_not_found():
    response = client.delete(
        "/activities/Chess%20Club/participants",
        params={"email": "unknown@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"


def test_removing_from_unknown_activity_returns_not_found():
    response = client.delete(
        "/activities/Unknown%20Club/participants",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
