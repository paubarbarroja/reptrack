import os

import pytest

# app.auth valida SECRET_KEY al importarse: hace falta una válida antes del import.
os.environ.setdefault("SECRET_KEY", "x" * 64)

from app.auth import MIN_SECRET_KEY_LENGTH, load_secret_key  # noqa: E402


@pytest.mark.parametrize(
    "value",
    ["", "change-me-in-production", "un-secreto-largo-y-aleatorio", "a" * (MIN_SECRET_KEY_LENGTH - 1)],
)
def test_rejects_missing_short_or_public_secret_key(monkeypatch, value):
    monkeypatch.setenv("SECRET_KEY", value)

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        load_secret_key()


def test_rejects_unset_secret_key(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        load_secret_key()


def test_accepts_strong_secret_key(monkeypatch):
    strong = "f" * MIN_SECRET_KEY_LENGTH
    monkeypatch.setenv("SECRET_KEY", strong)

    assert load_secret_key() == strong
