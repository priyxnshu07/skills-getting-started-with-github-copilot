import copy
import pytest
from fastapi.testclient import TestClient
from src.app import app, activities

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_activities():
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)

def test_root_redirects_to_static():
    # Arrange
    url = "/"
    # Act
    response = client.get(url, follow_redirects=False)
    # Assert
    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/static/index.html"

def test_get_activities():
    # Arrange
    url = "/activities"
    # Act
    response = client.get(url)
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Swimming Club" in data

def test_signup_for_activity_success():
    # Arrange
    activity_name = "Swimming Club"
    email = "newstudent@mergington.edu"
    # Act
    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity_name}"}
    assert email in activities[activity_name]["participants"]

def test_signup_for_activity_not_found():
    # Arrange
    activity_name = "Nonexistent Club"
    email = "student@mergington.edu"
    # Act
    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"

def test_signup_for_activity_already_signed_up():
    # Arrange
    activity_name = "Swimming Club"
    email = "repeat@mergington.edu"
    client.post(f"/activities/{activity_name}/signup", params={"email": email})
    # Act
    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"

def test_withdraw_from_activity_success():
    # Arrange
    activity_name = "Swimming Club"
    email = "withdraw@mergington.edu"
    client.post(f"/activities/{activity_name}/signup", params={"email": email})
    # Act
    response = client.delete(f"/activities/{activity_name}/withdraw", params={"email": email})
    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Withdrew {email} from {activity_name}"}
    assert email not in activities[activity_name]["participants"]

def test_withdraw_from_activity_not_enrolled():
    # Arrange
    activity_name = "Swimming Club"
    email = "notenrolled@mergington.edu"
    # Act
    response = client.delete(f"/activities/{activity_name}/withdraw", params={"email": email})
    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is not enrolled in this activity"

def test_get_student_activities():
    # Arrange
    activity_name = "Swimming Club"
    email = "enrolled@mergington.edu"
    client.post(f"/activities/{activity_name}/signup", params={"email": email})
    # Act
    response = client.get(f"/student/{email}/activities")
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert activity_name in data
