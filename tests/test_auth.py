def test_register_returns_user_without_password(client):
    r = client.post("/auth/register", json={"username": "alice", "password": "secret1"})
    assert r.status_code == 201
    data = r.json()
    assert data["username"] == "alice"
    assert data["role"] == "user"
    assert "password" not in data
    assert "password_hash" not in data


def test_duplicate_username_rejected(client):
    body = {"username": "alice", "password": "secret1"}
    client.post("/auth/register", json=body)
    assert client.post("/auth/register", json=body).status_code == 409


def test_wrong_password_rejected(client):
    client.post("/auth/register", json={"username": "alice", "password": "secret1"})
    r = client.post("/auth/login", data={"username": "alice", "password": "wrong-pass"})
    assert r.status_code == 401


def test_me_returns_current_user(client, auth):
    r = client.get("/auth/me", headers=auth)
    assert r.status_code == 200
    assert r.json()["username"] == "alice"