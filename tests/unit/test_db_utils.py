import os
import sqlite3
import app as myapp
from tests import fixtures


def test_get_all_databases(tmp_path, monkeypatch):
    # Create a fake DB file in the app directory
    app_dir = os.path.dirname(myapp.__file__)
    test_db = os.path.join(app_dir, 'dummy.db')
    if os.path.exists(test_db):
        os.remove(test_db)
    conn = sqlite3.connect(test_db)
    conn.execute('CREATE TABLE foo (id INTEGER PRIMARY KEY)')
    conn.commit()
    conn.close()

    dbs = myapp.get_all_databases()
    assert 'dummy' in dbs

    os.remove(test_db)


def test_get_tables_for_database(monkeypatch):
    # Use the test DB created by conftest via app.DB_PATH
    db_name = 'test_unified'
    tables = myapp.get_tables_for_database(db_name)
    # Minimal schema contains user_credentials and user_preferences
    assert 'user_credentials' in tables
    assert 'user_preferences' in tables


def test_get_table_schema_from_db():
    schema = myapp.get_table_schema_from_db('test_unified', 'user_credentials')
    # Expect to have columns username and password
    names = [c['name'] for c in schema]
    assert 'username' in names
    assert 'password' in names


def test_get_user_by_username_after_insert():
    username = 'dbutil_user'
    password = 'pass123'
    user_id = fixtures.insert_user(username=username, password=password)
    user = myapp.get_user_by_username(username)
    assert user is not None
    assert user['username'] == username
    assert user['user_id'] == user_id
