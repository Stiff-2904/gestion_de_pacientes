# radiografias/schemas/paciente.py
from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional

class PacienteCreate(BaseModel):
    nombre_completo: str = Field(..., min_length=3, max_length=200, example="Juan Pérez López")
    numero_identificacion: str = Field(..., min_length=1, max_length=50, example="1-1234-5678")
    descripcion_clinica: Optional[str] = Field(None, max_length=500, example="Radiografía de tórax, posible neumonía")
    fecha_estudio: date = Field(..., example="2026-04-17")

class PacienteUpdate(BaseModel):
    nombre_completo: Optional[str] = Field(None, min_length=3, max_length=200)
    numero_identificacion: Optional[str] = Field(None, min_length=1, max_length=50)
    descripcion_clinica: Optional[str] = Field(None, max_length=500)
    fecha_estudio: Optional[date] = None

class PacienteResponse(BaseModel):
    id: int
    nombre_completo: str
    numero_identificacion: str
    descripcion_clinica: Optional[str]
    fecha_estudio: date
    imagen_url: Optional[str]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True