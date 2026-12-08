from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


@pytest.fixture
def restore_activities():
    original_activities = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original_activities)


def test_list_activities(restore_activities):
    # Arrange

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == activities
    assert "Chess Club" in response.json()


def test_signup_adds_participant(restore_activities):
    # Arrange
    email = "new-student@example.com"

    # Act
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Chess Club"
    }
    assert email in activities["Chess Club"]["participants"]


def test_duplicate_signup_is_rejected(restore_activities):
    # Arrange
    email = "already-signed-up@example.com"
    activities["Chess Club"]["participants"].append(email)

    # Act
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is already signed up for this activity"
    }
    assert activities["Chess Club"]["participants"].count(email) == 1


def test_signup_for_missing_activity_returns_not_found(restore_activities):
    # Arrange
    email = "new-student@example.com"

    # Act
    response = client.post(
        "/activities/Unknown Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_removes_participant(restore_activities):
    # Arrange
    email = "leaving-student@example.com"
    activities["Chess Club"]["participants"].append(email)

    # Act
    response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Chess Club"
    }
    assert email not in activities["Chess Club"]["participants"]


def test_unregister_missing_participant_returns_not_found(restore_activities):
    # Arrange
    email = "not-registered@example.com"
    original_participants = deepcopy(activities["Chess Club"]["participants"])

    # Act
    response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }
    assert activities["Chess Club"]["participants"] == original_participants


def test_unregister_from_missing_activity_returns_not_found(restore_activities):
    # Arrange
    email = "leaving-student@example.com"

    # Act
    response = client.delete(
        "/activities/Unknown Club/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
