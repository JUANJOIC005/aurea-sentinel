"""Forma de los datos que entran en la API."""
from typing import Literal

from pydantic import BaseModel, Field

CORREO = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class PeticionLogin(BaseModel):
    correo: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=256)


class PeticionRegistro(BaseModel):
    nombre: str = Field(min_length=3, max_length=120)
    correo: str = Field(pattern=CORREO, max_length=254)
    password: str = Field(min_length=1, max_length=256)
    rol: Literal["supervisor", "tecnico", "auditor"]
    area: str | None = Field(default=None, pattern=r"^A[1-9]$")
    supervisor_id: int | None = Field(default=None, gt=0)
    motivo: str | None = Field(default=None, max_length=500)


# ── Sprint 4 (T19): Administrador ──
class PeticionAprobarCuenta(BaseModel):
    rol: Literal["supervisor", "tecnico", "auditor", "administrador"] | None = None
    area: str | None = Field(default=None, pattern=r"^A[1-9]$")
    supervisor_id: int | None = Field(default=None, gt=0)


class PeticionRechazarCuenta(BaseModel):
    motivo: str = Field(min_length=3, max_length=500)


class PeticionAltaCuenta(BaseModel):
    nombre: str = Field(min_length=3, max_length=120)
    correo: str = Field(pattern=CORREO, max_length=254)
    password: str = Field(min_length=1, max_length=256)
    rol: Literal["supervisor", "tecnico", "auditor", "administrador"]
    area: str | None = Field(default=None, pattern=r"^A[1-9]$")
    supervisor_id: int | None = Field(default=None, gt=0)
    codigo_mfa: str = Field(min_length=6, max_length=12)


class PeticionEditarCuenta(BaseModel):
    rol: Literal["supervisor", "tecnico", "auditor", "administrador"] | None = None
    area: str | None = Field(default=None, pattern=r"^A[1-9]$")
    supervisor_id: int | None = Field(default=None, gt=0)
    estado: Literal["activo", "bloqueado"] | None = None
    codigo_mfa: str = Field(min_length=6, max_length=12)


class PeticionAltaSensor(BaseModel):
    tag: str = Field(pattern=r"^[A-Z]{2}-\d{3}$")
    nombre: str = Field(min_length=3, max_length=120)
    magnitud: str = Field(min_length=2, max_length=60)
    unidad: str = Field(min_length=1, max_length=20)
    area: str = Field(pattern=r"^A[1-9]$")
    valor_nominal: float
    min_fisico: float
    max_fisico: float
    aviso_bajo: float | None = None
    alarma_bajo: float | None = None
    aviso_alto: float | None = None
    alarma_alto: float | None = None
    justificacion: str = Field(min_length=10, max_length=500)
    codigo_mfa: str = Field(min_length=6, max_length=12)


class PeticionUmbrales(BaseModel):
    aviso_bajo: float | None = None
    alarma_bajo: float | None = None
    aviso_alto: float | None = None
    alarma_alto: float | None = None
    justificacion: str = Field(min_length=10, max_length=500)
    codigo_mfa: str = Field(min_length=6, max_length=12)
