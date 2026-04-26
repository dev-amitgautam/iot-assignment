from app.core.security import create_access_token, decode_access_token


def test_create_and_decode_jwt() -> None:
    token = create_access_token("admin")
    payload = decode_access_token(token)
    assert payload["sub"] == "admin"
    assert "exp" in payload
