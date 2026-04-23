# radiografias/services/auth_service.py
import os
from datetime import datetime, timedelta
from jose import jwt
from sqlalchemy.orm import Session
from google.oauth2 import id_token
from google.auth.transport import requests
from rest_framework.exceptions import AuthenticationFailed
from radiografias.repositories.auth_repository import AuthRepository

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

        # Usar el repository correctamente
        auth_repo = AuthRepository(db)
        usuario = auth_repo.get_user_by_email(email)

        if not usuario:
            usuario = auth_repo.create_user(nombre=nombre, email=email)

        return usuario

    def crear_jwt(self, data: dict):
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=60)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

auth_service = AuthService()