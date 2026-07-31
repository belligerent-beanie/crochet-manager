import app as myapp


def test_create_yarn_requires_auth(client):
    resp = client.post('/api/yarns', json={'color': 'Red'})
    assert resp.status_code == 401


def test_create_and_list_yarn(client):
    # Signup
    client.post('/api/signup', json={'username': 'yarnuser', 'password': 'pwd12345', 'confirm_password': 'pwd12345'})

    # Create a yarn
    resp = client.post('/api/yarns', json={'color': 'Green', 'weight_class': 'DK', 'fiber_content': 'Cotton', 'yardage_per_skein': 150})
    assert resp.status_code == 201

    # List yarns page
    resp = client.get('/yarns')
    assert resp.status_code == 200
    assert b'Green' in resp.data
