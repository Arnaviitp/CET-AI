import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from .config import settings

def get_db_connection() -> sqlite3.Connection:
    """Creates a connection to the SQLite database with row factory."""
    conn = sqlite3.connect(settings.DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes tables in the SQLite database matching ARCHITECTURE.md."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Documents table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        filename TEXT NOT NULL,
        file_path TEXT NOT NULL,
        page_count INTEGER NOT NULL,
        is_institutional BOOLEAN DEFAULT 0,
        source_url TEXT NULL,
        retrieval_date TEXT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    # Chat sessions
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_sessions (
        id TEXT PRIMARY KEY,
        document_id TEXT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (document_id) REFERENCES documents(id)
    );
    """)
    
    # Chat messages
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_messages (
        id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL,
        sender TEXT NOT NULL,
        content TEXT NOT NULL,
        citations_json TEXT NULL,
        verified BOOLEAN DEFAULT 1,
        engine TEXT DEFAULT 'verified-grounded',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES chat_sessions(id)
    );
    """)
    
    # Study artifacts
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS study_artifacts (
        id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        artifact_type TEXT NOT NULL,
        content_json TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (document_id) REFERENCES documents(id)
    );
    """)
    
    conn.commit()
    conn.close()

def log_chat_message(
    message_id: str,
    session_id: str,
    sender: str,
    content: str,
    citations: Optional[List[Dict[str, Any]]] = None,
    verified: bool = True,
    engine: str = "grounded"
):
    """Logs a user or assistant chat message to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Ensure session exists
    cursor.execute("INSERT OR IGNORE INTO chat_sessions (id) VALUES (?)", (session_id,))
    
    citations_json = json.dumps(citations, ensure_ascii=False) if citations else None
    cursor.execute("""
        INSERT INTO chat_messages (id, session_id, sender, content, citations_json, verified, engine)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (message_id, session_id, sender, content, citations_json, 1 if verified else 0, engine))
    
    conn.commit()
    conn.close()

def get_session_messages(session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieves previous chat messages for a given session."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, session_id, sender, content, citations_json, verified, engine, created_at
        FROM chat_messages
        WHERE session_id = ?
        ORDER BY created_at ASC
        LIMIT ?
    """, (session_id, limit))
    rows = cursor.fetchall()
    conn.close()
    
    messages = []
    for row in rows:
        citations = json.loads(row["citations_json"]) if row["citations_json"] else []
        messages.append({
            "id": row["id"],
            "session_id": row["session_id"],
            "sender": row["sender"],
            "content": row["content"],
            "citations": citations,
            "verified": bool(row["verified"]),
            "engine": row["engine"],
            "created_at": row["created_at"]
        })
    return messages
