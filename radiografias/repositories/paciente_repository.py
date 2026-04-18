# radiografias/repositories/paciente_repository.py
from sqlalchemy.orm import Session
from sqlalchemy import or_
from radiografias.models.paciente import Paciente
from radiografias.schemas.paciente import PacienteCreate, PacienteUpdate
from typing import Optional

class PacienteRepository:

    def get_all(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 10,
        search: Optional[str] = None,
        order_by: str = "id"
    ):
        query = db.query(Paciente)

        # Filtro de búsqueda
        if search:
            query = query.filter(
                or_(
                    Paciente.nombre_completo.ilike(f"%{search}%"),
                    Paciente.numero_identificacion.ilike(f"%{search}%")
                )
            )

        # Ordenamiento
        if hasattr(Paciente, order_by):
            query = query.order_by(getattr(Paciente, order_by))

        total = query.count()
        pacientes = query.offset(skip).limit(limit).all()

        return pacientes, total

    def get_by_id(self, db: Session, paciente_id: int):
        return db.query(Paciente).filter(Paciente.id == paciente_id).first()

    def get_by_identificacion(self, db: Session, numero_identificacion: str):
        return db.query(Paciente).filter(
            Paciente.numero_identificacion == numero_identificacion
        ).first()

    def create(self, db: Session, datos: PacienteCreate):
        paciente = Paciente(
            nombre_completo=datos.nombre_completo,
            numero_identificacion=datos.numero_identificacion,
            descripcion_clinica=datos.descripcion_clinica,
            fecha_estudio=datos.fecha_estudio,
        )
        db.add(paciente)
        db.commit()
        db.refresh(paciente)
        return paciente

    def update(self, db: Session, paciente: Paciente, datos: PacienteUpdate):
        for campo, valor in datos.model_dump(exclude_unset=True).items():
            setattr(paciente, campo, valor)
        db.commit()
        db.refresh(paciente)
        return paciente

    def update_imagen(self, db: Session, paciente: Paciente, imagen_url: str):
        paciente.imagen_url = imagen_url
        db.commit()
        db.refresh(paciente)
        return paciente

    def delete(self, db: Session, paciente: Paciente):
        db.delete(paciente)
        db.commit()
        return True

paciente_repository = PacienteRepository()