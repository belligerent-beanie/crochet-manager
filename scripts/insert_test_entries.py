#!/usr/bin/env python3
"""Script to insert temporary test entries into the test DB.

Usage:
  python scripts/insert_test_entries.py

This script will try to call the running Flask app endpoints (localhost:4321) to create a user via /api/signup.
If the app isn't running, it will insert directly into the test DB file using werkzeug for password hashing.

It creates:
- user: username and password printed at the end
- one yarn linked to that user
- one project for that user
"""
import os
import sqlite3
import json
import requests
from pathlib import Path
from werkzeug.security import generate_password_hash
import time
from app import slugify

APP_URL = os.environ.get('APP_URL', 'http://localhost:4321')
APP_SIGNUP = f"{APP_URL}/api/signup"
APP_YARNS = f"{APP_URL}/api/yarns"
APP_PROJECTS = f"{APP_URL}/api/projects"

# Determine test DB path
DEFAULT_DB = Path(__file__).parent.parent / 'test_unified.db'
_db_env = os.environ.get('TEST_DB_PATH')
USE_TEST_DB = os.environ.get('USE_TEST_DB')
if _db_env:
    TEST_DB = Path(_db_env)
elif USE_TEST_DB:
    TEST_DB = DEFAULT_DB
else:
    TEST_DB = DEFAULT_DB


def create_via_api(username, password):
    s = requests.Session()
    try:
        r = s.post(APP_SIGNUP, json={
            'username': username,
            'password': password,
            'confirm_password': password,
            'dark_mode': 0
        }, timeout=5)
        if r.status_code not in (200, 201):
            print('API signup returned', r.status_code, r.text)
            return None
        # Create yarn
        y = s.post(APP_YARNS, json={
            'color': 'Ocean Blue',
            'weight_class': 'DK',
            'fiber_content': 'Merino Wool',
            'yardage_per_skein': 225
        }, timeout=5)
        # Create project
        p = s.post(APP_PROJECTS, json={
            'name': 'Sample Scarf',
            'description': 'Temporary project created for tests',
            'status': 'Sketching/Designing'
        }, timeout=5)
        return True
    except Exception as e:
        print('API calls failed:', e)
        return None


def create_directly(username, password):
    conn = sqlite3.connect(TEST_DB)
    cursor = conn.cursor()
    # Ensure foreign_keys
    cursor.execute('PRAGMA foreign_keys = ON')

    # Create user
    password_hash = generate_password_hash(password)
    cursor.execute("INSERT INTO user_credentials (username, password) VALUES (?, ?)", (username, password_hash))
    user_id = cursor.lastrowid
    cursor.execute("INSERT INTO user_preferences (user_id, dark_mode) VALUES (?, ?)", (user_id, 0))

    # Insert yarn
    cursor.execute(
        "INSERT INTO yarns (color, weight_class, fiber_content, yardage_per_skein, created_by) VALUES (?, ?, ?, ?, ?)",
        ('Ocean Blue', 'DK', 'Merino Wool', 225, user_id)
    )

    # Determine next project_id for this user
    cursor.execute("SELECT COALESCE(MAX(project_id), 0) + 1 as next_id FROM projects WHERE user_id = ?", (user_id,))
    next_project_id = cursor.fetchone()[0]
    project_slug = slugify('Sample Scarf')
    slug_is_id = 0 if not project_slug.isdigit() else 1
    cursor.execute(
        "INSERT INTO projects (user_id, project_id, name, project_slug, slug_is_id, description, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (user_id, next_project_id, 'Sample Scarf', project_slug, slug_is_id, 'Temporary project created for tests', 'Sketching/Designing')
    )

    conn.commit()
    conn.close()
    return user_id


def main():
    username = 'test_user'
    password = 'TestPass123!'

    print('Using test DB path:', TEST_DB)

    # Ensure DB exists
    if not TEST_DB.exists():
        print('Test DB does not exist. Creating schema...')
        TEST_DB.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(TEST_DB)
        sql_path = Path(__file__).parent.parent / 'tests' / 'test_data' / 'initial_schema.sql'
        if sql_path.exists():
            conn.executescript(sql_path.read_text())
        conn.commit()
        conn.close()

    # Try API create first
    created = create_via_api(username, password)
    if created:
        print('Created entries via running app API')
    else:
        user_id = create_directly(username, password)
        print('Inserted entries directly into test DB. user_id=', user_id)

    print('\nCredentials:')
    print('username:', username)
    print('password:', password)
    print('\nNote: If you used the API flow, the app session should have the user logged in for the running test client.\n')


if __name__ == '__main__':
    main()
