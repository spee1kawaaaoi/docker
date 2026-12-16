import logging
import os
from contextlib import contextmanager
from typing import Iterator

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("practice-api")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "practice_db"),
    "user": os.getenv("DB_USER", "practice_user"),
    "password": os.getenv("DB_PASSWORD", ""),
    "connect_timeout": 3,
}

app = FastAPI(
    title="Docker Isolation Practice API",
    description="Учебный API для демонстрации Docker-сегментации.",
    version="1.0.0",
)


@contextmanager
def get_connection() -> Iterator[psycopg.Connection]:
    conn = None
    try:
        conn = psycopg.connect(**DB_CONFIG)
        yield conn
    finally:
        if conn is not None:
            conn.close()


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


@app.get("/")
def root():
    return {
        "project": "docker-isolated-infrastructure",
        "message": "API работает. Используйте /health и /items.",
    }


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return {"status": "ok", "database": "connected"}
    except Exception:
        logger.exception("Проверка БД не пройдена")
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.get("/items")
def list_items():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id, name FROM items ORDER BY id")
                rows = cur.fetchall()
        return [{"id": row[0], "name": row[1]} for row in rows]
    except Exception:
        logger.exception("Не удалось получить список items")
        raise HTTPException(status_code=503, detail="Database query failed")


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO items (name) VALUES (%s) RETURNING id, name",
                    (item.name,),
                )
                row = cur.fetchone()
            conn.commit()
        return {"id": row[0], "name": row[1]}
    except Exception:
        logger.exception("Не удалось создать item")
        raise HTTPException(status_code=503, detail="Database write failed")