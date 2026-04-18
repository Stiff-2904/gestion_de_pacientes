# radiografias/models/paciente.py
from sqlalchemy import Column, Integer, String, Date, DateTime, Text
from sqlalchemy.sql import func
from radiografias.core.database import Base

class Paciente(Base):
    __tablename__ = "pacientes"

    id = Column(Integer, primary_key=True, index=True)
    nombre_completo = Column(String(200), nullable=False)
    numero_identificacion = Column(String(50), unique=True, nullable=False)
    descripcion_clinica = Column(Text, nullable=True)
    fecha_estudio = Column(Date, nullable=False)
    imagen_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())