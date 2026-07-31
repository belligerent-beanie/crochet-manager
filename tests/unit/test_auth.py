import json


def test_signup_and_login_flow(client):
    # Signup
    resp = client.post('/api/signup', json={
        'username': 'newuser',
        'password': 'password123',
        'confirm_password': 'password123',
        'dark_mode': 1
    })
    assert resp.status_code == 201
    data = resp.get_json()
    assert data.get('success') is True

    # Login
    resp = client.post('/api/login', json={
        'username': 'newuser',
        'password': 'password123'
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert data.get('success') is True
    assert 'dark_mode' in data


def test_signup_with_existing_username(client):
    # Create a user manually
    client.post('/api/signup', json={
        'username': 'duplicate',
        'password': 'password123',
        'confirm_password': 'password123'
    })
    # Try signing up again
    resp = client.post('/api/signup', json={
        'username': 'duplicate',
        'password': 'password123',
        'confirm_password': 'password123'
    })
    assert resp.status_code == 400
    data = resp.get_json()
    assert 'error' in data
