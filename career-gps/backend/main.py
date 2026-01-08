from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import json
import os

app = FastAPI()

# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend
app.mount("/static", StaticFiles(directory="static", html=True), name="static")

@app.get("/")
def index():
    return FileResponse(os.path.join("static", "index.html"))
# Load roles data
with open("roles.json") as f:
    ROLES = json.load(f)

class ChatInput(BaseModel):
    role: str
    skills: str
    projects: str
    months: int
    message: str  # User message

def normalize(text):
    return [x.strip().lower() for x in text.split(",") if x.strip()]

@app.post("/chat")
def chat(data: ChatInput):
    role_data = ROLES.get(data.role)
    if not role_data:
        return {"reply": f"⚠️ Role '{data.role}' not found in database."}

    user_skills = normalize(data.skills)
    user_projects = normalize(data.projects)
    req_skills = role_data["skills"]
    req_projects = role_data["projects"]

    missing_skills = list(set(req_skills) - set(user_skills))
    missing_projects = list(set(req_projects) - set(user_projects))

    # Simple AI response logic
    user_msg = data.message.lower()
    if "score" in user_msg:
        score = int((len(set(req_skills) & set(user_skills))/len(req_skills))*40 + 
                    (len(set(req_projects) & set(user_projects))/len(req_projects))*30 + 
                    (10 if data.months >= 6 else 5))
        risk = "High" if score < 40 else "Medium" if score < 70 else "Low"
        reply = f"Your career risk score is {score}. Risk level: {risk}."
    elif "missing skills" in user_msg:
        reply = f"Your missing skills are: {', '.join(missing_skills) or 'None'}."
    elif "projects" in user_msg:
        reply = f"Suggested projects to improve your profile: {', '.join(missing_projects) or 'None'}."
    else:
        reply = ("Hello! I am your Career Mentor 🤖. You can ask me things like:\n"
                 "- 'Show my career score'\n"
                 "- 'List missing skills'\n"
                 "- 'What projects should I do?'")

    return {"reply": reply}
