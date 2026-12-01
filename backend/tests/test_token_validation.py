import os

import pytest
from fastapi import HTTPException
from jose import jwt

os.environ.setdefault("SECRET_KEY", "x" * 64)
os.environ.setdefault("DATABASE_URL", "postgresql://u:p@localhost:5432/db")

from app import auth  # noqa: E402


@pytest.mark.parametrize("claims", [{}, {"sub": "not-a-number"}, {"sub": None}])
def test_token_with_invalid_subject_returns_401_not_500(claims):
    token = jwt.encode(claims, auth.SECRET_KEY, algorithm=auth.ALGORITHM)

    with pytest.raises(HTTPException) as exc_info:
        auth.get_current_user(token=token, db=None)

    assert exc_info.value.status_code == 401


def test_token_signed_with_other_key_returns_401():
    token = jwt.encode({"sub": "1"}, "y" * 64, algorithm=auth.ALGORITHM)

    with pytest.raises(HTTPException) as exc_info:
        auth.get_current_user(token=token, db=None)

    assert exc_info.value.status_code == 401
