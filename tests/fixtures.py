import sqlite3
from werkzeug.security import generate_password_hash
import app as myapp


def insert_user(username='fixture_user', password='password', dark_mode=0):
    conn = sqlite3.connect(myapp.DB_PATH)
    cursor = conn.cursor()
    password_hash = generate_password_hash(password)
    cursor.execute("INSERT INTO user_credentials (username, password) VALUES (?, ?)", (username, password_hash))
    user_id = cursor.lastrowid
    cursor.execute("INSERT INTO user_preferences (user_id, dark_mode) VALUES (?, ?)", (user_id, dark_mode))
    conn.commit()
    conn.close()
    return user_id


def insert_yarn(color='Blue', weight_class='Worsted', fiber_content='Wool', yardage_per_skein=200, created_by=None):
    conn = sqlite3.connect(myapp.DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO yarns (color, weight_class, fiber_content, yardage_per_skein, created_by) VALUES (?, ?, ?, ?, ?)",
        (color, weight_class, fiber_content, yardage_per_skein, created_by)
    )
    yarn_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return yarn_id


def insert_project(user_id, project_id, name='Sample Project', description='', status='Sketching/Designing'):
    conn = sqlite3.connect(myapp.DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO projects (user_id, project_id, name, description, status) VALUES (?, ?, ?, ?, ?)",
        (user_id, project_id, name, description, status)
    )
    conn.commit()
    conn.close()
    return (user_id, project_id)
