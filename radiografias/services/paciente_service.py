# radiografias/services/paciente_service.py
from sqlalchemy.orm import Session
from radiografias.repositories.paciente_repository import paciente_repository
from radiografias.schemas.paciente import PacienteCreate, PacienteUpdate
from rest_framework.exceptions import ValidationError, NotFound
from typing import Optional
import cloudinary.uploader

class PacienteService:

    def listar_pacientes(
        self,
        db: Session,
        page: int = 1,
        limit: int = 10,
        search: Optional[str] = None,
        order_by: str = "id"
    ):
        skip = (page - 1) * limit
        pacientes, total = paciente_repository.get_all(
            db, skip=skip, limit=limit, search=search, order_by=order_by
        )
        return {
            "total": total,
            "page": page,
            "limit": limit,
            "results": pacientes
        }

    def obtener_paciente(self, db: Session, paciente_id: int):
        paciente = paciente_repository.get_by_id(db, paciente_id)
        if not paciente:
            raise NotFound(f"Paciente con id {paciente_id} no encontrado")
        return paciente

    def crear_paciente(self, db: Session, datos: PacienteCreate):
        # Verificar que no exista ya ese número de identificación
        existente = paciente_repository.get_by_identificacion(
            db, datos.numero_identificacion
        )
        if existente:
            raise ValidationError(
                f"Ya existe un paciente con identificación {datos.numero_identificacion}"
            )
        return paciente_repository.create(db, datos)

    def actualizar_paciente(self, db: Session, paciente_id: int, datos: PacienteUpdate):
        paciente = self.obtener_paciente(db, paciente_id)

        # Si viene nuevo número de identificación verificar que no exista
        if datos.numero_identificacion:
            existente = paciente_repository.get_by_identificacion(
                db, datos.numero_identificacion
            )
            if existente and existente.id != paciente_id:
                raise ValidationError(
                    f"Ya existe un paciente con identificación {datos.numero_identificacion}"
                )

        return paciente_repository.update(db, paciente, datos)

    def subir_imagen(self, db: Session, paciente_id: int, archivo):
        paciente = self.obtener_paciente(db, paciente_id)

        # Validar tipo de archivo
        tipos_permitidos = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
        if archivo.content_type not in tipos_permitidos:
            raise ValidationError("Solo se permiten imágenes JPG, PNG o WEBP")

        # Validar tamaño (máximo 5MB)
        max_size = 5 * 1024 * 1024
        if archivo.size > max_size:
            raise ValidationError("La imagen no puede superar los 5MB")

        # Subir a Cloudinary
        resultado = cloudinary.uploader.upload(
            archivo,
            folder="radiografias",
            resource_type="image"
        )

        imagen_url = resultado.get("secure_url")
        return paciente_repository.update_imagen(db, paciente, imagen_url)

    def eliminar_paciente(self, db: Session, paciente_id: int):
        paciente = self.obtener_paciente(db, paciente_id)
        paciente_repository.delete(db, paciente)
        return {"mensaje": "Paciente eliminado correctamente"}

paciente_service = PacienteService()