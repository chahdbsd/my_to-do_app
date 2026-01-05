# =============================================================================
# 🐍 Backend API - FastAPI + PostgreSQL (todos)
# =============================================================================

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from typing import List
import psycopg2


# =============================================================================
# 🚀 APP
# =============================================================================

app = FastAPI(
    title="Votre Projet Microservices",
    description="API REST pour le projet final ESIEA",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://192.168.56.11:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# 🗃️ DB HELPERS
# =============================================================================

def get_db_password() -> str:
    # En container: /run/secrets/db_password existe
    secret_path = os.getenv("DB_PASSWORD_FILE", "/run/secrets/db_password")
    with open(secret_path, "r", encoding="utf-8") as f:
        return f.read().strip()

def get_db_connection():
    pwd = open("/run/secrets/db_password").read().strip()
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=pwd
    )

# =============================================================================
# 📦 MODELS
# =============================================================================

class TodoCreate(BaseModel):
    title: str
    done: bool = False

class Todo(TodoCreate):
    id: int

class TodoUpdate(BaseModel):
    done: bool



# =============================================================================
# 🏥 HEALTH
# =============================================================================

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": "backend-api", "version": "1.0.0"}


# =============================================================================
# ✅ TODOS CRUD (PostgreSQL)
# =============================================================================

@app.get("/todos", response_model=List[Todo], tags=["Todos"])
def list_todos():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, title, done FROM todos ORDER BY id;")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [{"id": r[0], "title": r[1], "done": r[2]} for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {e}")

@app.post("/todos", response_model=Todo, tags=["Todos"])
def create_todo(todo: TodoCreate):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO todos (title, done) VALUES (%s, %s) RETURNING id;",
            (todo.title, todo.done),
        )
        new_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return {"id": new_id, "title": todo.title, "done": todo.done}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {e}")

@app.delete("/todos/{todo_id}", tags=["Todos"])
def delete_todo(todo_id: int):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM todos WHERE id = %s RETURNING id;", (todo_id,))
        deleted = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()

        if not deleted:
            raise HTTPException(status_code=404, detail="Todo not found")

        return {"message": f"Todo {todo_id} deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {e}")


@app.put("/todos/{todo_id}", response_model=Todo, tags=["Todos"])
def update_todo(todo_id: int, payload: TodoUpdate):
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "UPDATE todos SET done = %s WHERE id = %s RETURNING id, title, done;",
            (payload.done, todo_id)
        )
        row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()

        if not row:
            raise HTTPException(status_code=404, detail="Todo not found")

        return {"id": row[0], "title": row[1], "done": row[2]}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {e}")

