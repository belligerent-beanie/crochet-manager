#!/usr/bin/env python3
"""
Seed temporary entries into the unified SQLite database for development.
This script is idempotent: it will not duplicate existing seed data.

Usage:
    python seed_temp_entries.py
"""
from pathlib import Path
import sqlite3
import sys

try:
    import app as myapp
    DB_PATH = Path(getattr(myapp, 'DB_PATH', Path(__file__).parent / 'unified_database.db'))
except Exception:
    DB_PATH = Path(__file__).parent / 'unified_database.db'

from werkzeug.security import generate_password_hash


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def ensure_user(conn, username='seed_user', password='password'):
    cur = conn.cursor()
    cur.execute('SELECT user_id FROM user_credentials WHERE username = ?', (username,))
    row = cur.fetchone()
    if row:
        return row[0], False

    pw_hash = generate_password_hash(password)
    cur.execute('INSERT INTO user_credentials (username, password) VALUES (?, ?)', (username, pw_hash))
    user_id = cur.lastrowid
    # Insert preferences if table exists
    try:
        cur.execute('INSERT OR IGNORE INTO user_preferences (user_id, dark_mode) VALUES (?, ?)', (user_id, 0))
    except Exception:
        pass
    conn.commit()
    return user_id, True


def ensure_yarn(conn, color, weight_class='Worsted', fiber='Wool', yardage=200, created_by=None):
    cur = conn.cursor()
    cur.execute('SELECT id FROM yarns WHERE color = ? AND weight_class = ? AND COALESCE(created_by, NULL) IS ?', (color, weight_class, created_by))
    # Note: SQLite's handling of NULL in parameter comparisons can be tricky; instead check by color+weight+created_by separately
    cur.execute('SELECT id FROM yarns WHERE color = ? AND weight_class = ? AND (created_by IS ? OR created_by = ?)', (color, weight_class, created_by, created_by))
    row = cur.fetchone()
    if row:
        return row[0], False
    cur.execute('INSERT INTO yarns (color, weight_class, fiber_content, yardage_per_skein, created_by) VALUES (?, ?, ?, ?, ?)',
                (color, weight_class, fiber, yardage, created_by))
    yarn_id = cur.lastrowid
    conn.commit()
    return yarn_id, True


def ensure_project(conn, user_id, name, description='', status='Sketching/Designing'):
    cur = conn.cursor()
    cur.execute('SELECT project_id FROM projects WHERE user_id = ? AND name = ?', (user_id, name))
    row = cur.fetchone()
    if row:
        return row[0], False
    # compute next project_id for this user
    cur.execute('SELECT COALESCE(MAX(project_id), 0) + 1 FROM projects WHERE user_id = ?', (user_id,))
    next_id = cur.fetchone()[0]
    cur.execute('INSERT INTO projects (user_id, project_id, name, description, status) VALUES (?, ?, ?, ?, ?)',
                (user_id, next_id, name, description, status))
    conn.commit()
    return next_id, True


def main():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}. Please create the database before running this script.")
        sys.exit(1)

    conn = get_conn()

    user_id, created_user = ensure_user(conn, username='seed_user', password='password')
    print(f"User 'seed_user' -> id={user_id} {'(created)' if created_user else '(exists)'}")

    yarn1_id, yarn1_created = ensure_yarn(conn, color='Temp Blue', weight_class='Worsted', fiber='Wool', yardage=200, created_by=None)
    print(f"Yarn 'Temp Blue' (global) -> id={yarn1_id} {'(created)' if yarn1_created else '(exists)'}")

    yarn2_id, yarn2_created = ensure_yarn(conn, color='Seed Yarn', weight_class='DK', fiber='Cotton', yardage=150, created_by=user_id)
    print(f"Yarn 'Seed Yarn' (created_by seed_user) -> id={yarn2_id} {'(created)' if yarn2_created else '(exists)'}")

    proj1_id, proj1_created = ensure_project(conn, user_id, name='Seed Project', description='Temporary seed project')
    print(f"Project 'Seed Project' -> project_id={proj1_id} {'(created)' if proj1_created else '(exists)'}")

    proj2_id, proj2_created = ensure_project(conn, user_id, name='Another Seed Project', description='Another temporary project')
    print(f"Project 'Another Seed Project' -> project_id={proj2_id} {'(created)' if proj2_created else '(exists)'}")

    conn.close()
    print('Seeding complete.')


if __name__ == '__main__':
    main()
