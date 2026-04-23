# radiografias/core/middleware.py
from jose import jwt, JWTError
from django.conf import settings
from rest_framework.response import Response
from rest_framework import status
import json

class JWTAuthMiddleware:
    """
    Middleware que valida el JWT en endpoints protegidos.
    """
    RUTAS_PUBLICAS = [
        '/api/auth/google/',
        '/api/docs/',
        '/api/schema/',
        '/admin/',
    ]

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Permitir rutas públicas sin token
        for ruta in self.RUTAS_PUBLICAS:
            if request.path.startswith(ruta):
                return self.get_response(request)

        # Verificar token en rutas protegidas
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return self._unauthorized("Token de autenticación requerido")

        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET,
                algorithms=[settings.JWT_ALGORITHM]
            )
            request.user_payload = payload
        except JWTError:
            return self._unauthorized("Token inválido o expirado")

        return self.get_response(request)

    def _unauthorized(self, mensaje):
        from django.http import JsonResponse
        return JsonResponse(
            {"error": mensaje},
            status=401
        )