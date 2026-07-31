import sqlite3
import pytest
from pathlib import Path
import os
import json

import app as myapp
from werkzeug.security import generate_password_hash


SCHEMA_SQL = Path(__file__).parent / "test_data" / "initial_schema.sql"


@pytest.fixture(scope='session')
def init_test_db(tmp_path, request, monkeypatch):
    # Place the test DB next to the app module so functions that build paths relative to the app file work
    app_dir = Path(myapp.__file__).parent
    db_path = app_dir / "test_unified.db"

    # Remove existing test DB if present
    try:
        if db_path.exists():
            db_path.unlink()
    except Exception:
        pass

    # Ensure directory for test data exists
    test_data_dir = Path(__file__).parent / 'test_data'
    test_data_dir.mkdir(parents=True, exist_ok=True)

    # Initialize DB
    conn = sqlite3.connect(db_path)
    conn.execute('PRAGMA foreign_keys = ON')

    # Load schema SQL from file if present, otherwise use minimal inline schema
    if SCHEMA_SQL.exists():
        sql = SCHEMA_SQL.read_text()
    else:
        sql = """
        CREATE TABLE user_credentials (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        );

        CREATE TABLE user_preferences (
            user_id INTEGER PRIMARY KEY,
            dark_mode INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES user_credentials(user_id)
        );

        CREATE TABLE yarns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            color TEXT,
            weight_class TEXT,
            fiber_content TEXT,
            yardage_per_skein REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by INTEGER,
            FOREIGN KEY (created_by) REFERENCES user_credentials(user_id)
        );

        CREATE TABLE projects (
            user_id INTEGER NOT NULL,
            project_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'Sketching/Designing',
            image BLOB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            PRIMARY KEY (user_id, project_id),
            FOREIGN KEY (user_id) REFERENCES user_credentials(user_id)
        );

        CREATE TABLE inventory (
            user_id INTEGER NOT NULL,
            yarn_id INTEGER NOT NULL,
            dye_lot TEXT DEFAULT 'unknown',
            display_name TEXT NOT NULL,
            quantity REAL NOT NULL,
            quantity_unit TEXT NOT NULL,
            cost_per_unit REAL,
            purchase_date TEXT,
            notes TEXT,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES user_credentials(user_id),
            FOREIGN KEY (yarn_id) REFERENCES yarns(id)
        );

        CREATE TABLE project_yarns (
            user_id INTEGER NOT NULL,
            project_id INTEGER NOT NULL,
            yarn_id INTEGER NOT NULL,
            quantity_needed REAL,
            quantity_used REAL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES user_credentials(user_id),
            FOREIGN KEY (project_id) REFERENCES projects(project_id),
            FOREIGN KEY (yarn_id) REFERENCES yarns(id)
        );
        """

    conn.executescript(sql)
    conn.commit()
    conn.close()

    # Monkeypatch the app DB path so get_db_connection and other helpers use the test DB
    monkeypatch.setattr(myapp, 'DB_PATH', db_path)

    yield db_path

    # Teardown: remove test DB
    try:
        if db_path.exists():
            db_path.unlink()
    except Exception:
        pass


@pytest.fixture
def client(init_test_db):
    myapp.app.config['TESTING'] = True
    return myapp.app.test_client()


@pytest.fixture
def create_user(init_test_db):
    def _create(username='testuser', password='password', dark_mode=0):
        conn = sqlite3.connect(myapp.DB_PATH)
        cursor = conn.cursor()
        password_hash = generate_password_hash(password)
        cursor.execute("INSERT INTO user_credentials (username, password) VALUES (?, ?)", (username, password_hash))
        user_id = cursor.lastrowid
        cursor.execute("INSERT INTO user_preferences (user_id, dark_mode) VALUES (?, ?)", (user_id, dark_mode))
        conn.commit()
        conn.close()
        return user_id
    return _create
