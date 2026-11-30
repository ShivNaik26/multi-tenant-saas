from typing import Literal
import os
import uuid

from dotenv import load_dotenv

load_dotenv("backend/.env")

from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from pydantic import BaseModel

from backend.auth import router as auth_router, verify_id_token

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

app = FastAPI(
    title="Multi-Tenant SaaS API",
    description="Task management API with tenant isolation",
    version="1.0.0"
)
app.include_router(auth_router)
class TaskCreate(BaseModel):
    title: str
    description: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: Literal["PENDING", "IN_PROGRESS", "COMPLETED"] | None = None

# Temporary local development identity.
# Replace this with verified Cognito JWT authentication
# before any production deployment.
def get_tenant_id(request: Request):
    id_token = request.cookies.get("cognito_id")

    if not id_token:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    claims = verify_id_token(id_token)
    cognito_sub = claims.get("sub")

    with SessionLocal() as db:
        result = db.execute(
            text("""
                SELECT tenant_id
                FROM users
                WHERE cognito_sub = :cognito_sub
            """),
            {"cognito_sub": cognito_sub}
        ).first()

        if not result:
            raise HTTPException(
                status_code=403,
                detail="User is not mapped to a tenant"
            )

        return str(result.tenant_id)


@app.get("/")
def home():
    return {"message": "Multi-Tenant SaaS API is running"}


@app.get("/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.post("/tasks")
def create_task(
    task: TaskCreate,
    tenant_id: str = Depends(get_tenant_id)
):
    with SessionLocal() as db:
        task_id = str(uuid.uuid4())

        db.execute(
            text("""
                INSERT INTO tasks
                (id, tenant_id, title, description, status)
                VALUES
                (:id, :tenant_id, :title, :description, 'PENDING')
            """),
            {
                "id": task_id,
                "tenant_id": tenant_id,
                "title": task.title,
                "description": task.description
            }
        )
        db.commit()

        return {
            "message": "Task created",
            "id": task_id,
            "tenant_id": tenant_id
        }


@app.get("/tasks")
def list_tasks(tenant_id: str = Depends(get_tenant_id)):
    with SessionLocal() as db:
        result = db.execute(
            text("""
                SELECT id, title, description, status
                FROM tasks
                WHERE tenant_id = :tenant_id
                ORDER BY created_at DESC
            """),
            {"tenant_id": tenant_id}
        )

        return [dict(row) for row in result.mappings().all()]


@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    with SessionLocal() as db:
        result = db.execute(
            text("""
                DELETE FROM tasks
                WHERE id = :task_id
                AND tenant_id = :tenant_id
            """),
            {"task_id": task_id, "tenant_id": tenant_id}
        )
        db.commit()

        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

        return {"message": "Task deleted"}

@app.put("/tasks/{task_id}")
def update_task(
    task_id: str,
    task: TaskUpdate,
    tenant_id: str = Depends(get_tenant_id)
):
    updates = task.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    allowed_fields = {"title", "description", "status"}

    if not set(updates).issubset(allowed_fields):
        raise HTTPException(status_code=400, detail="Invalid fields")

    set_clause = ", ".join(
        f"{field} = :{field}" for field in updates
    )

    updates["task_id"] = task_id
    updates["tenant_id"] = tenant_id

    with SessionLocal() as db:
        result = db.execute(
            text(f"""
                UPDATE tasks
                SET {set_clause}
                WHERE id = :task_id
                AND tenant_id = :tenant_id
            """),
            updates
        )
        db.commit()

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

    return {"message": "Task updated successfully"}