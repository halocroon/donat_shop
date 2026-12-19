def test_quote_adds_commission(client):
    r = client.get("/topup/quote", params={"platform": "steam", "amount": 1000})
    assert r.status_code == 200
    assert r.json() == {"platform": "steam", "amount": 1000, "fee": 100, "total": 1100}


def test_quote_rounds_fee_up(client):
    r = client.get("/topup/quote", params={"platform": "epic", "amount": 105})
    assert r.json()["fee"] == 11
    assert r.json()["total"] == 116


def test_quote_rejects_amount_out_of_range(client):
    assert client.get("/topup/quote", params={"platform": "steam", "amount": 50}).status_code == 422
    assert client.get("/topup/quote", params={"platform": "steam", "amount": 20000}).status_code == 422