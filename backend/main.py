from fastapi import FastAPI, HTTPException, Depends
from database import engine
from sqlalchemy import insert, select
from models import users, organizations, tasks, audit_logs, metadata
from auth import hash_password, verify_password, create_token
from jose import jwt
import uuid
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import requests
from fastapi.responses import RedirectResponse
import os

app = FastAPI()

# =========================
# STARTUP
# =========================
@app.on_event("startup")
def startup():
    metadata.create_all(engine)

# =========================
# ENV
# =========================
SECRET_KEY = os.getenv("SECRET_KEY", "supersecret")
ALGORITHM = "HS256"

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:8001/auth/google/callback")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

# =========================
# CORS
# =========================
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# =========================
# AUTH
# =========================
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        return jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except:
        raise HTTPException(401, "Invalid token")

# =========================
# ROOT
# =========================
@app.get("/")
def root():
    return {"message": "Backend running 🚀"}

# =========================
# SIGNUP / LOGIN
# =========================
@app.post("/signup")
def signup(email: str, password: str):
    with engine.begin() as conn:
        existing = conn.execute(select(users).where(users.c.email == email)).fetchone()
        if existing:
            raise HTTPException(400, "User already exists")

        conn.execute(insert(users).values(
            id=str(uuid.uuid4()),
            email=email,
            password_hash=hash_password(password),
            organization_id=None,
            role="member"
        ))

    return {"message": "User created"}

@app.post("/login")
def login(email: str, password: str):
    with engine.begin() as conn:
        user = conn.execute(select(users).where(users.c.email == email)).fetchone()

        if not user:
            raise HTTPException(400, "User not found")

        if not verify_password(password, user.password_hash):
            raise HTTPException(400, "Invalid password")

        token = create_token({
            "user_id": str(user.id),
            "organization_id": str(user.organization_id) if user.organization_id else None,
            "role": user.role
        })

    return {"access_token": token}

# =========================
# ORG
# =========================
@app.post("/create-org")
def create_org(name: str, user=Depends(get_current_user)):
    with engine.begin() as conn:
        org_id = str(uuid.uuid4())

        conn.execute(insert(organizations).values(id=org_id, name=name))

        conn.execute(
            users.update()
            .where(users.c.id == user["user_id"])
            .values(organization_id=org_id, role="admin")
        )

    return {"access_token": create_token({
        "user_id": user["user_id"],
        "organization_id": org_id,
        "role": "admin"
    })}

@app.post("/join-org")
def join_org(org_id: str, user=Depends(get_current_user)):
    with engine.begin() as conn:

        org = conn.execute(
            select(organizations).where(organizations.c.id == org_id)
        ).fetchone()

        if not org:
            raise HTTPException(404, "Organization not found")

        conn.execute(
            users.update()
            .where(users.c.id == user["user_id"])
            .values(organization_id=org_id, role="member")
        )

    return {"access_token": create_token({
        "user_id": user["user_id"],
        "organization_id": org_id,
        "role": "member"
    })}

# =========================
# TASKS
# =========================
VALID_STATUS = ["pending", "in-progress", "done"]

@app.post("/tasks")
def create_task(title: str, description: str, user=Depends(get_current_user)):
    if not user["organization_id"]:
        raise HTTPException(400, "Join organization first")

    with engine.begin() as conn:
        task_id = str(uuid.uuid4())

        conn.execute(insert(tasks).values(
            id=task_id,
            title=title,
            description=description,
            status="pending",
            organization_id=user["organization_id"],
            created_by=user["user_id"],
            assigned_to=user["user_id"]
        ))

        conn.execute(insert(audit_logs).values(
            id=str(uuid.uuid4()),
            task_id=task_id,
            action="created",
            performed_by=user["user_id"],
            timestamp=str(datetime.utcnow())
        ))

    return {"message": "Task created"}

@app.get("/tasks")
def get_tasks(user=Depends(get_current_user)):
    with engine.begin() as conn:
        result = conn.execute(
            select(tasks).where(tasks.c.organization_id == user["organization_id"])
        ).fetchall()

    return [dict(row._mapping) for row in result]

@app.put("/tasks/{task_id}")
def update_task(task_id: str, title: str = None, description: str = None, status: str = None, user=Depends(get_current_user)):
    with engine.begin() as conn:

        task = conn.execute(select(tasks).where(tasks.c.id == task_id)).fetchone()

        if not task:
            raise HTTPException(404, "Task not found")

        if str(task.organization_id) != user["organization_id"]:
            raise HTTPException(403, "Wrong organization")

        if user["role"] != "admin" and str(task.created_by) != user["user_id"]:
            raise HTTPException(403, "Only admin or creator can modify")

        update_data = {}

        if title is not None:
            update_data["title"] = title

        if description is not None:
            update_data["description"] = description

        if status is not None:
            if status not in VALID_STATUS:
                raise HTTPException(400, "Invalid status")
            update_data["status"] = status

        conn.execute(tasks.update().where(tasks.c.id == task_id).values(**update_data))

        conn.execute(insert(audit_logs).values(
            id=str(uuid.uuid4()),
            task_id=task_id,
            action="updated",
            performed_by=user["user_id"],
            timestamp=str(datetime.utcnow())
        ))

    return {"message": "Updated"}

@app.put("/tasks/{task_id}/assign")
def assign_task(task_id: str, user_id: str, user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Only admin")

    with engine.begin() as conn:

        task = conn.execute(select(tasks).where(tasks.c.id == task_id)).fetchone()
        target_user = conn.execute(select(users).where(users.c.id == user_id)).fetchone()

        if not task or not target_user:
            raise HTTPException(404, "Not found")

        if str(task.organization_id) != user["organization_id"]:
            raise HTTPException(403, "Wrong org")

        if str(target_user.organization_id) != user["organization_id"]:
            raise HTTPException(403, "User not in org")

        conn.execute(tasks.update().where(tasks.c.id == task_id).values(assigned_to=user_id))

        conn.execute(insert(audit_logs).values(
            id=str(uuid.uuid4()),
            task_id=task_id,
            action="assigned",
            performed_by=user["user_id"],
            timestamp=str(datetime.utcnow())
        ))

    return {"message": "Assigned"}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: str, user=Depends(get_current_user)):
    with engine.begin() as conn:

        task = conn.execute(select(tasks).where(tasks.c.id == task_id)).fetchone()

        if not task:
            raise HTTPException(404, "Task not found")

        if str(task.organization_id) != user["organization_id"]:
            raise HTTPException(403, "Wrong organization")

        if user["role"] != "admin" and str(task.created_by) != user["user_id"]:
            raise HTTPException(403, "Only admin or creator can delete")

        conn.execute(tasks.delete().where(tasks.c.id == task_id))

    return {"message": "Deleted"}

# =========================
# LOGS (SECURE)
# =========================
@app.get("/logs")
def get_logs(user=Depends(get_current_user)):
    with engine.begin() as conn:

        # only logs from user's org
        org_tasks = conn.execute(
            select(tasks.c.id).where(tasks.c.organization_id == user["organization_id"])
        ).fetchall()

        task_ids = [t.id for t in org_tasks]

        if not task_ids:
            return []

        logs = conn.execute(
            select(audit_logs).where(audit_logs.c.task_id.in_(task_ids))
        ).fetchall()

    return [dict(l._mapping) for l in logs]

# =========================
# GOOGLE AUTH
# =========================
@app.get("/auth/google")
def google_login():
    return RedirectResponse(
        f"https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={GOOGLE_CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        "&response_type=code"
        "&scope=openid email profile"
    )

@app.get("/auth/google/callback")
def google_callback(code: str):

    token_res = requests.post("https://oauth2.googleapis.com/token", data={
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    })

    token_json = token_res.json()

    if "access_token" not in token_json:
        raise HTTPException(400, token_json)

    user_info = requests.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={"Authorization": f"Bearer {token_json['access_token']}"}
    ).json()

    email = user_info["email"]

    with engine.begin() as conn:
        user = conn.execute(select(users).where(users.c.email == email)).fetchone()

        if not user:
            user_id = str(uuid.uuid4())
            conn.execute(insert(users).values(
                id=user_id,
                email=email,
                password_hash="google",
                organization_id=None,
                role="member"
            ))
        else:
            user_id = str(user.id)

    token = create_token({
        "user_id": user_id,
        "organization_id": None,
        "role": "member"
    })

    return RedirectResponse(f"{FRONTEND_URL}/oauth-success?token={token}")