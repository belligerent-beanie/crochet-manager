import json
import app as myapp
from tests import fixtures


def test_create_project_requires_auth(client):
    resp = client.post('/api/projects', json={'name': 'NoAuth'})
    assert resp.status_code == 401


def test_create_project_and_list(client):
    # Signup and login using API
    client.post('/api/signup', json={'username': 'projuser', 'password': 'pwd12345', 'confirm_password': 'pwd12345'})

    # Create project
    resp = client.post('/api/projects', json={'name': 'My Project', 'description': 'desc'})
    assert resp.status_code == 201

    # Verify listing on /projects page (requires session cookies from client)
    resp = client.get('/projects')
    assert resp.status_code == 200
    assert b'My Project' in resp.data
