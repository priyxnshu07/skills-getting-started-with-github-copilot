"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# In-memory activity database
activities = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"],
        "category": "Club"
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"],
        "category": "Academic"
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"],
        "category": "Sports"
    },
    "Art Club": {
        "description": "Express creativity through painting, drawing, and digital art",
        "schedule": "Wednesdays, 3:00 PM - 4:30 PM",
        "max_participants": 15,
        "participants": ["sarah@mergington.edu"],
        "category": "Arts"
    },
    "Debate Team": {
        "description": "Develop public speaking and critical thinking skills",
        "schedule": "Tuesdays, 4:00 PM - 5:30 PM",
        "max_participants": 20,
        "participants": ["alex@mergington.edu", "maya@mergington.edu", "ryan@mergington.edu"],
        "category": "Academic"
    },
    "Basketball Team": {
        "description": "School basketball team for competitive play",
        "schedule": "Mondays and Thursdays, 3:30 PM - 5:00 PM",
        "max_participants": 25,
        "participants": ["jake@mergington.edu", "lisa@mergington.edu", "tom@mergington.edu", "anna@mergington.edu"],
        "category": "Sports"
    },
    "Drama Club": {
        "description": "Theater",
        "schedule": "Wed 4pm",
        "max_participants": 20,
        "participants": [],
        "category": "Artistic"
    },
    "Photography Club": {
        "description": "Photo",
        "schedule": "Thu 4pm",
        "max_participants": 15,
        "participants": [],
        "category": "Artistic"
    },
    "Math Olympiad": {
        "description": "Math",
        "schedule": "Mon 4pm",
        "max_participants": 15,
        "participants": [],
        "category": "Academic"
    },
    "Science Club": {
        "description": "Science",
        "schedule": "Fri 4pm",
        "max_participants": 18,
        "participants": [],
        "category": "Academic"
    },
    "Soccer Team": {
        "description": "Soccer",
        "schedule": "Tue 4pm",
        "max_participants": 22,
        "participants": [],
        "category": "Sports"
    },
    "Swimming Club": {
        "description": "Swim",
        "schedule": "Mon 4pm",
        "max_participants": 18,
        "participants": [],
        "category": "Sports"
    }

}


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.get("/student/{email}/activities")
def get_student_activities(email: str):
    """Get all activities a student is enrolled in"""
    enrolled_activities = {}
    for activity_name, details in activities.items():
        if email in details["participants"]:
            enrolled_activities[activity_name] = details
    return enrolled_activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Check if student is already signed up
    if email in activity["participants"]:
        raise HTTPException(status_code=400, detail="Student is already signed up for this activity")

    # Check if activity is full
    if len(activity["participants"]) >= activity["max_participants"]:
        raise HTTPException(status_code=400, detail="Activity is full")

    # Add student
    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/withdraw")
def withdraw_from_activity(activity_name: str, email: str):
    """Withdraw a student from an activity"""
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    activity = activities[activity_name]
    if email not in activity["participants"]:
        raise HTTPException(status_code=400, detail="Student is not enrolled in this activity")

    activity["participants"].remove(email)
    return {"message": f"Withdrew {email} from {activity_name}"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
