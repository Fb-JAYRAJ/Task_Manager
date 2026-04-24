from pydantic import BaseModel

class UserSignup(BaseModel):
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class OrgCreate(BaseModel):
    name: str

class TaskCreate(BaseModel):
    title: str
    description: str

class TaskUpdate(BaseModel):
    title: str

class TaskAssign(BaseModel):
    user_id: str