from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema
from radiografias.services.auth_service import auth_service
from radiografias.schemas.auth_schema import TokenResponse
from radiografias.core.database import SessionLocal  # Importante para conectar con la DB
from django.urls import path
from radiografias.schemas.auth_schema import TokenResponse, LoginRequest # Importa el nuevo
from rest_framework.permissions import AllowAny

@extend_schema(
    summary="Login con Google",
    description="Recibe el token de Google, registra al usuario y devuelve un JWT",
    request=LoginRequest,
    responses={200: TokenResponse}
)
@api_view(['POST'])
@permission_classes([AllowAny])
@authentication_classes([])
def login_google(request):
    # Abrimos la sesión de la base de datos (Estilo SQLAlchemy)
    db = SessionLocal()
    try:
        token_google = request.data.get('token')
        if not token_google:
            return Response({"error": "Falta el token de Google"}, status=status.HTTP_400_BAD_REQUEST)

        # 1. Validar con Google (Lógica del servicio)
        user_info_google = auth_service.validar_google_token(token_google)

        # 2. Persistir o recuperar el usuario de nuestra base de datos usuarios.db
        # Pasamos 'db' para que el servicio pueda hacer el query/commit
        usuario = auth_service.obtener_o_crear_usuario(db, user_info_google)

        # 3. Crear nuestro propio JWT usando la información de nuestra DB
        token_interno = auth_service.crear_jwt({
            "sub": usuario.email,
            "id": usuario.id,
            "name": usuario.nombre
        })

        # 4. Respuesta exitosa con el esquema TokenResponse
        return Response({
            "access_token": token_interno,
            "token_type": "bearer",
            "email": usuario.email,
            "nombre": usuario.nombre
        })
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_401_UNAUTHORIZED)

    finally:
        db.close()

urlpatterns = [
    path('auth/google/', login_google),
]