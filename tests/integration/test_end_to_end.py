def test_end_to_end_logout_and_protection(client):
    # Signup and create resources
    client.post('/api/signup', json={'username': 'e2euser', 'password': 'e2epass', 'confirm_password': 'e2epass'})
    client.post('/api/projects', json={'name': 'E2E Project'})
    client.post('/api/yarns', json={'color': 'Yellow', 'weight_class': 'Bulky', 'fiber_content': 'Wool', 'yardage_per_skein': 120})

    # Ensure pages accessible
    resp = client.get('/projects')
    assert resp.status_code == 200

    # Logout
    client.get('/logout')

    # Pages should redirect to auth
    resp = client.get('/projects', follow_redirects=False)
    assert resp.status_code in (302, 303)

    resp = client.get('/yarns', follow_redirects=False)
    assert resp.status_code in (302, 303)
