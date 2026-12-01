from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict, Field

# Límites de entrada: evitan cuerpos gigantes (CPU de bcrypt, BD llena) y datos absurdos.
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128  # bcrypt solo usa los primeros 72 bytes
NAME_MAX_LENGTH = 100
NOTES_MAX_LENGTH = 2000
MAX_SETS_PER_SESSION = 100


# --- Auth ---

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)
    name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH)


class UserLogin(BaseModel):
    email: EmailStr
    # Sin mínimo: las cuentas antiguas pueden tener contraseñas más cortas.
    password: str = Field(max_length=PASSWORD_MAX_LENGTH)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    name: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- Exercise (catálogo global, el mismo listado para todos) ---

class ExerciseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    category: Optional[str] = None
    muscle_group: Optional[str] = None


# --- Workout set ---

class WorkoutSetCreate(BaseModel):
    exercise_id: int = Field(ge=1)
    set_number: int = Field(default=1, ge=1, le=100)
    weight_kg: float = Field(ge=0, le=1000, allow_inf_nan=False)
    reps: int = Field(ge=1, le=1000)
    rpe: Optional[float] = Field(default=None, ge=0, le=10, allow_inf_nan=False)


class WorkoutSetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    exercise_id: int
    exercise_name: Optional[str] = None
    set_number: int
    weight_kg: float
    reps: int
    rpe: Optional[float] = None


# --- Workout session ---

class WorkoutSessionCreate(BaseModel):
    date: Optional[date] = None
    notes: Optional[str] = Field(default=None, max_length=NOTES_MAX_LENGTH)
    sets: List[WorkoutSetCreate] = Field(default_factory=list, max_length=MAX_SETS_PER_SESSION)


class WorkoutSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    date: date
    notes: Optional[str] = None
    sets: List[WorkoutSetOut] = []


# --- Progress ---

class ProgressPoint(BaseModel):
    date: date
    max_weight_kg: float
    volume_kg: float  # sum(weight * reps) for that day


class ProgressOut(BaseModel):
    exercise_id: int
    exercise_name: str
    points: List[ProgressPoint]
