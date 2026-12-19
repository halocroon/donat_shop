from app.services.bot import DEFAULT_REPLY


def test_create_session(client, auth):
    r = client.post("/chat/session", headers=auth)
    assert r.status_code == 201
    assert r.json()["id"] > 0


def test_send_message_saves_both_messages(client, auth, session_id):
    r = client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "хочу возврат"},
        headers=auth,
    )
    assert r.status_code == 200
    data = r.json()
    assert data["user_message"]["sender"] == "user"
    assert data["user_message"]["text"] == "хочу возврат"
    assert data["bot_message"]["sender"] == "bot"
    assert "Возврат возможен" in data["bot_message"]["text"]

    history = client.get(f"/chat/history/{session_id}", headers=auth).json()
    assert [m["sender"] for m in history["messages"]] == ["user", "bot"]


def test_history_keeps_order(client, auth, session_id):
    for text in ("привет", "как пополнить steam"):
        client.post("/chat/message", json={"session_id": session_id, "text": text}, headers=auth)
    history = client.get(f"/chat/history/{session_id}", headers=auth).json()
    assert [m["sender"] for m in history["messages"]] == ["user", "bot", "user", "bot"]
    assert history["messages"][0]["text"] == "привет"
    assert history["messages"][2]["text"] == "как пополнить steam"


def test_unknown_text_gets_default_reply(client, auth, session_id):
    r = client.post("/chat/message", json={"session_id": session_id, "text": "qwerty"}, headers=auth)
    assert r.json()["bot_message"]["text"] == DEFAULT_REPLY


def test_empty_message_rejected(client, auth, session_id):
    r = client.post("/chat/message", json={"session_id": session_id, "text": "   "}, headers=auth)
    assert r.status_code == 422


def test_missing_session_returns_404(client, auth):
    r = client.post("/chat/message", json={"session_id": 9999, "text": "привет"}, headers=auth)
    assert r.status_code == 404
    assert client.get("/chat/history/9999", headers=auth).status_code == 404


def test_invalid_session_id_returns_422(client, auth):
    assert client.get("/chat/history/0", headers=auth).status_code == 422
    r = client.post("/chat/message", json={"session_id": 0, "text": "привет"}, headers=auth)
    assert r.status_code == 422


def test_foreign_session_is_forbidden(client, auth, other_auth, session_id):
    assert client.get(f"/chat/history/{session_id}", headers=other_auth).status_code == 403
    r = client.post("/chat/message", json={"session_id": session_id, "text": "привет"}, headers=other_auth)
    assert r.status_code == 403


def test_history_requires_token(client, session_id):
    assert client.get(f"/chat/history/{session_id}").status_code == 401