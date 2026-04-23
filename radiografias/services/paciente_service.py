from sqlalchemy.orm import Session
from radiografias.repositories.paciente_repository import paciente_repository
from radiografias.schemas.paciente import PacienteCreate, PacienteUpdate
from rest_framework.exceptions import ValidationError, NotFound
from typing import Optional
from django.utils import timezone
from django.conf import settings
from cloudinary.utils import cloudinary_url
import jwt
from datetime import timedelta
import cloudinary.uploader
import re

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

        tipos_permitidos = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
        if archivo.content_type not in tipos_permitidos:
            raise ValidationError("Solo se permiten imágenes JPG, PNG o WEBP")

        max_size = 5 * 1024 * 1024
        if archivo.size > max_size:
            raise ValidationError("La imagen no puede superar los 5MB")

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

    def obtener_imagen_segura(self, db: Session, paciente_id: int, user_id: str):
        paciente = self.obtener_paciente(db, paciente_id)
        if not paciente.imagen_url:
            raise NotFound("El paciente no tiene radiografía asociada")

        match = re.search(r"/upload/(?:v\d+/)?([^?]+)", paciente.imagen_url)
        if not match:
            raise ValidationError("Formato de URL de imagen inválido")
        public_id = match.group(1)

        now = timezone.now()
        cutoff = now.replace(hour=23, minute=59, second=0, microsecond=0)

        if now < cutoff:
            return {
                "url": paciente.imagen_url,
                "requires_signature": False,
                "message": "Imagen accesible públicamente hasta las 23:59"
            }

        expiry_mins = getattr(settings, "SIGNED_URL_EXPIRY_MINUTES", 10)
        expires_at = now + timedelta(minutes=expiry_mins)
        expires_ts = int(expires_at.timestamp())

        signed_url, _ = cloudinary_url(public_id, sign_url=True, expires_at=expires_ts, secure=True)

        user_token = jwt.encode(
            {"user_id": user_id, "public_id": public_id, "exp": expires_ts},
            settings.SECRET_KEY,
            algorithm="HS256"
        )

        return {
            "url": f"{signed_url}&user_token={user_token}",
            "expires_at": expires_at.isoformat(),
            "requires_signature": True,
            "message": "Imagen protegida. URL válida por tiempo limitado."
        }

paciente_service = PacienteService()