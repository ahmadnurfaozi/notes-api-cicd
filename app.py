# Small notes API backed by PostgreSQL.

import os
import socket

import psycopg
from flask import Flask, jsonify, request

app = Flask(__name__)


def get_conn():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "notes"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
    )


def ensure_table(conn):
    # The lock stops two workers from creating the table at the same moment.
    conn.execute("SELECT pg_advisory_xact_lock(1)")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS notes ("
        " id SERIAL PRIMARY KEY,"
        " text TEXT NOT NULL,"
        " created_at TIMESTAMPTZ DEFAULT now())"
    )


@app.errorhandler(psycopg.OperationalError)
def database_error(error):
    app.logger.error("Database connection failed: %s", error)
    return jsonify(error="database is unreachable"), 503


@app.get("/health")
def health():
    """The process is alive. Does not touch the database."""
    return jsonify(
        status="ok",
        version=os.getenv("APP_VERSION", "dev"),
        hostname=socket.gethostname(),
    )


@app.get("/ready")
def ready():
    """The app can serve requests, so the database must answer."""
    with get_conn() as conn:
        conn.execute("SELECT 1")
    return jsonify(status="ready")


@app.get("/notes")
def list_notes():
    with get_conn() as conn:
        ensure_table(conn)
        rows = conn.execute(
            "SELECT id, text, created_at FROM notes ORDER BY id"
        ).fetchall()
    return jsonify(
        [{"id": r[0], "text": r[1], "created_at": r[2].isoformat()} for r in rows]
    )


@app.post("/notes")
def add_note():
    data = request.get_json(silent=True)
    text = data.get("text") if isinstance(data, dict) else None
    if not isinstance(text, str) or not text.strip():
        return jsonify(error='body must be JSON: {"text": "..."}'), 400
    with get_conn() as conn:
        ensure_table(conn)
        row = conn.execute(
            "INSERT INTO notes (text) VALUES (%s) RETURNING id", (text.strip(),)
        ).fetchone()
    return jsonify(id=row[0], text=text.strip()), 201