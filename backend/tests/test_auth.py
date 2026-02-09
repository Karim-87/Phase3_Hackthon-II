import pytest
from datetime import datetime, timedelta
from jose import jwt
from fastapi import HTTPException
from app.middleware.auth import extract_token, validate_token, get_user_id_from_token, verify_user_access
from unittest.mock import MagicMock

AUTH_SECRET = "test-secret-key"


@pytest.fixture(autouse=True)
def mock_settings(monkeypatch):
    monkeypatch.setattr("app.middleware.auth.settings.AUTH_SECRET", AUTH_SECRET)


def make_token(sub: str = "user1", exp_hours: int = 24) -> str:
    payload = {
        "sub": sub,
        "exp": datetime.utcnow() + timedelta(hours=exp_hours),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, AUTH_SECRET, algorithm="HS256")


def make_request(auth_header: str = None) -> MagicMock:
    headers = {"Authorization": auth_header} if auth_header else {}
    request = MagicMock()
    request.headers = headers
    return request


def test_missing_token_401():
    """Test that missing Authorization header returns 401."""
    request = make_request()
    with pytest.raises(HTTPException) as exc_info:
        extract_token(request)
    assert exc_info.value.status_code == 401


def test_invalid_token_401():
    """Test that invalid token returns 401."""
    with pytest.raises(HTTPException) as exc_info:
        validate_token("invalid.token.here")
    assert exc_info.value.status_code == 401


def test_expired_token_401():
    """Test that expired token returns 401."""
    payload = {
        "sub": "user1",
        "exp": datetime.utcnow() - timedelta(hours=1),
        "iat": datetime.utcnow() - timedelta(hours=25),
    }
    token = jwt.encode(payload, AUTH_SECRET, algorithm="HS256")
    with pytest.raises(HTTPException) as exc_info:
        validate_token(token)
    assert exc_info.value.status_code == 401


def test_valid_token_extracts_user_id():
    """Test that valid token returns correct user_id."""
    token = make_token("test_user_123")
    claims = validate_token(token)
    assert claims["sub"] == "test_user_123"


def test_user_id_mismatch_403():
    """Test that path user_id != JWT user_id returns 403."""
    with pytest.raises(HTTPException) as exc_info:
        verify_user_access("user_a", "user_b")
    assert exc_info.value.status_code == 403
