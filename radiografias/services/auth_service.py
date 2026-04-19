import os
from datetime import datetime, timedelta
from jose import jwt
from sqlalchemy.orm import Session
from google.oauth2 import id_token
from google.auth.transport import requests
from rest_framework.exceptions import AuthenticationFailed
# Importamos el modelo que creamos y la base de datos
from radiografias.models.usuario import Usuario

class AuthService:
    def __init__(self):
        self.secret_key = os.getenv("JWT_SECRET")
        self.algorithm = os.getenv("JWT_ALGORITHM", "HS256")
        self.client_id = os.getenv("GOOGLE_CLIENT_ID")

    def validar_google_token(self, token_google: str):
        try:
            idinfo = id_token.verify_oauth2_token(token_google, requests.Request(), self.client_id)
            return idinfo
        except Exception:
            raise AuthenticationFailed("Token de Google inválido")

    def obtener_o_crear_usuario(self, db: Session, user_info: dict):
        email = user_info.get('email')
        nombre = user_info.get('name')

        # Buscar si ya existe en la DB de SQLite
        usuario = db.query(Usuario).filter(Usuario.email == email).first()

        # Si no existe, lo registramos (Persistencia requerida en el examen)
        if not usuario:
            usuario = Usuario(email=email, nombre=nombre)
            db.add(usuario)
            db.commit()
            db.refresh(usuario)
        return usuario

    def crear_jwt(self, data: dict):
        to_encode = data.copy()
        # El examen pide que el token expire (seguridad)
        expire = datetime.utcnow() + timedelta(minutes=60)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

auth_service = AuthService()