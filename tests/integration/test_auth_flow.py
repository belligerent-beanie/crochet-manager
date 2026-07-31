def test_full_auth_flow_and_project_creation(client):
    # Signup
    resp = client.post('/api/signup', json={'username': 'intuser', 'password': 'intpass', 'confirm_password': 'intpass'})
    assert resp.status_code == 201

    # Login (should already be logged in but test anyway)
    resp = client.post('/api/login', json={'username': 'intuser', 'password': 'intpass'})
    assert resp.status_code == 200

    # Create project
    resp = client.post('/api/projects', json={'name': 'Integration Project'})
    assert resp.status_code == 201

    # Create yarn
    resp = client.post('/api/yarns', json={'color': 'Black', 'weight_class': 'Worsted', 'fiber_content': 'Acrylic', 'yardage_per_skein': 180})
    assert resp.status_code == 201

    # List pages require session; call projects and yarns
    resp = client.get('/projects')
    assert resp.status_code == 200
    assert b'Integration Project' in resp.data

    resp = client.get('/yarns')
    assert resp.status_code == 200
    assert b'Black' in resp.data
