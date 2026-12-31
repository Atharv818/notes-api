import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATABASE_URL = os.environ["DATABASE_URL"]


def run_query(sql, params=()):
    with psycopg.connect(DATABASE_URL) as conn:
        cursor = conn.execute(sql, params)
        return cursor.fetchall() if cursor.description else []


@asynccontextmanager
async def lifespan(app):
    run_query("CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, text TEXT NOT NULL)")
    yield


app = FastAPI(lifespan=lifespan)


class Note(BaseModel):
    text: str


@app.get("/notes")
def list_notes():
    return dict(run_query("SELECT id, text FROM notes ORDER BY id"))


@app.post("/notes", status_code=201)
def add_note(note: Note):
    rows = run_query("INSERT INTO notes (text) VALUES (%s) RETURNING id", (note.text,))
    return {"id": rows[0][0], "text": note.text}


@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    if not run_query("DELETE FROM notes WHERE id = %s RETURNING id", (note_id,)):
        raise HTTPException(status_code=400, detail="Note not found")
    return {"deleted": note_id}