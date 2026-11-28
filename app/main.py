import os
import time
from contextlib import asynccontextmanager

import psycopg2
import redis
from fastapi import FastAPI
from pydantic import BaseModel, Field


class NoteCreate(BaseModel):
    text: str = Field(min_length=1, max_length=500)


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "notes"),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
        connect_timeout=3,
    )


redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    username=os.getenv("REDIS_USERNAME") or None,
    password=os.getenv("REDIS_PASSWORD") or None,
    decode_responses=True,
    socket_connect_timeout=3,
)


@asynccontextmanager
async def lifespan(app):
    for attempt in range(10):
        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        CREATE TABLE IF NOT EXISTS notes (
                            id SERIAL PRIMARY KEY,
                            text VARCHAR(500) NOT NULL
                        )
                        """
                    )
            break
        except psycopg2.OperationalError:
            if attempt == 9:
                raise
            time.sleep(2)
    yield


app = FastAPI(title="Заметки", lifespan=lifespan)


@app.get("/")
def read_root():
    return {"message": "API заметок"}


@app.get("/health")
def health_check():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    redis_client.ping()
    return {"status": "ok", "database": "ok", "redis": "ok"}


@app.get("/notes")
def get_notes():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, text FROM notes ORDER BY id")
            notes = cursor.fetchall()
    return [{"id": note[0], "text": note[1]} for note in notes]


@app.post("/notes", status_code=201)
def create_note(note: NoteCreate):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO notes (text) VALUES (%s) RETURNING id, text",
                (note.text,),
            )
            created_note = cursor.fetchone()
    return {"id": created_note[0], "text": created_note[1]}
