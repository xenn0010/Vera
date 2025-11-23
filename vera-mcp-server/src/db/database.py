import sqlite3
import json
import os
from datetime import datetime
from ..config import Config

DB_PATH = os.path.join(Config.WORKSPACE_DIR, "vera.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database tables."""
    os.makedirs(Config.WORKSPACE_DIR, exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Projects Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Assets Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER,
            type TEXT NOT NULL,
            path TEXT NOT NULL,
            metadata TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects (id)
        )
    ''')
    
    # Chat History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

# --- CRUD Operations ---

def create_project(name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO projects (name) VALUES (?)', (name,))
    project_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return project_id

def add_asset(project_id, asset_type, path, metadata=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    meta_json = json.dumps(metadata) if metadata else "{}"
    cursor.execute(
        'INSERT INTO assets (project_id, type, path, metadata) VALUES (?, ?, ?, ?)',
        (project_id, asset_type, path, meta_json)
    )
    asset_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return asset_id

def add_message(project_id, role, content):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO chat_history (project_id, role, content) VALUES (?, ?, ?)',
        (project_id, role, content)
    )
    msg_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return msg_id

def get_chat_history(project_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM chat_history WHERE project_id = ? ORDER BY timestamp ASC', (project_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_assets(project_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM assets WHERE project_id = ? ORDER BY created_at DESC', (project_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
