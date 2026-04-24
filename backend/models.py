from sqlalchemy import Table, Column, String, MetaData
from sqlalchemy.dialects.postgresql import UUID

metadata = MetaData()

# USERS
users = Table(
    "users",
    metadata,
    Column("id", UUID, primary_key=True),
    Column("email", String, unique=True),
    Column("password_hash", String),
    Column("organization_id", UUID),
    Column("role", String),
)

# ORGANIZATIONS
organizations = Table(
    "organizations",
    metadata,
    Column("id", UUID, primary_key=True),
    Column("name", String),
)

# TASKS
tasks = Table(
    "tasks",
    metadata,
    Column("id", UUID, primary_key=True),
    Column("title", String),
    Column("description", String),
    Column("status", String),
    Column("organization_id", UUID),
    Column("created_by", UUID),
    Column("assigned_to", UUID),
)

# AUDIT LOGS (UPDATED)
audit_logs = Table(
    "audit_logs",
    metadata,
    Column("id", UUID, primary_key=True),
    Column("task_id", UUID),
    Column("action", String),
    Column("performed_by", UUID),
    Column("timestamp", String),  # ✅ NEW
)