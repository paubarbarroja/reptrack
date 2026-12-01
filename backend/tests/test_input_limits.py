import math

import pytest
from pydantic import ValidationError

from app.schemas import (
    MAX_SETS_PER_SESSION,
    NOTES_MAX_LENGTH,
    PASSWORD_MAX_LENGTH,
    PASSWORD_MIN_LENGTH,
    UserCreate,
    UserLogin,
    WorkoutSessionCreate,
    WorkoutSetCreate,
)

VALID_SET = {"exercise_id": 1, "set_number": 1, "weight_kg": 80.0, "reps": 8, "rpe": 8}


def test_register_rejects_short_and_huge_passwords():
    for password in ("a" * (PASSWORD_MIN_LENGTH - 1), "a" * (PASSWORD_MAX_LENGTH + 1)):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", password=password, name="Pau")


def test_register_accepts_password_within_limits():
    user = UserCreate(email="a@b.com", password="a" * PASSWORD_MIN_LENGTH, name="Pau")

    assert user.name == "Pau"


def test_login_keeps_accepting_short_legacy_passwords_but_caps_length():
    assert UserLogin(email="a@b.com", password="abc").password == "abc"

    with pytest.raises(ValidationError):
        UserLogin(email="a@b.com", password="a" * (PASSWORD_MAX_LENGTH + 1))


@pytest.mark.parametrize(
    "override",
    [
        {"weight_kg": -1},
        {"weight_kg": 1001},
        {"weight_kg": math.inf},
        {"weight_kg": math.nan},
        {"reps": 0},
        {"reps": 10**9},
        {"rpe": 11},
        {"set_number": 0},
        {"exercise_id": 0},
    ],
)
def test_workout_set_rejects_out_of_range_values(override):
    with pytest.raises(ValidationError):
        WorkoutSetCreate(**{**VALID_SET, **override})


def test_session_rejects_too_many_sets_and_huge_notes():
    with pytest.raises(ValidationError):
        WorkoutSessionCreate(sets=[VALID_SET] * (MAX_SETS_PER_SESSION + 1))

    with pytest.raises(ValidationError):
        WorkoutSessionCreate(notes="x" * (NOTES_MAX_LENGTH + 1))


def test_session_accepts_valid_payload():
    session = WorkoutSessionCreate(notes="Pierna", sets=[VALID_SET])

    assert len(session.sets) == 1
