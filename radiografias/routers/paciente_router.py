from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from radiografias.services.paciente_service import paciente_service
from radiografias.schemas.paciente import PacienteCreate, PacienteUpdate, PacienteResponse
from radiografias.core.database import SessionLocal
from django.urls import path

def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        pass

@extend_schema(
    summary="Listar pacientes",
    description="Retorna la lista de pacientes con paginación, búsqueda y ordenamiento",
    parameters=[
        OpenApiParameter("page", OpenApiTypes.INT, description="Número de página", default=1),
        OpenApiParameter("limit", OpenApiTypes.INT, description="Resultados por página", default=10),
        OpenApiParameter("search", OpenApiTypes.STR, description="Buscar por nombre o identificación"),
        OpenApiParameter("order_by", OpenApiTypes.STR, description="Campo para ordenar", default="id"),
    ],
    responses={200: PacienteResponse}
)
@api_view(['GET'])
def listar_pacientes(request):
    db = SessionLocal()
    try:
        page = int(request.query_params.get('page', 1))
        limit = int(request.query_params.get('limit', 10))
        search = request.query_params.get('search', None)
        order_by = request.query_params.get('order_by', 'id')

        resultado = paciente_service.listar_pacientes(
            db, page=page, limit=limit, search=search, order_by=order_by
        )

        resultado['results'] = [
            PacienteResponse.model_validate(p).model_dump() 
            for p in resultado['results']
        ]
        return Response(resultado)
    finally:
        db.close()

@extend_schema(
    summary="Crear paciente",
    description="Crea un nuevo registro de paciente",
    request=PacienteCreate,
    responses={201: PacienteResponse}
)
@api_view(['POST'])
def crear_paciente(request):
    db = SessionLocal()
    try:
        datos = PacienteCreate(**request.data)
        paciente = paciente_service.crear_paciente(db, datos)
        return Response(
            PacienteResponse.model_validate(paciente).model_dump(),
            status=status.HTTP_201_CREATED
        )
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    finally:
        db.close()

@extend_schema(
    summary="Obtener paciente",
    description="Retorna un paciente por su ID",
    responses={200: PacienteResponse}
)
@api_view(['GET'])
def obtener_paciente(request, paciente_id):
    db = SessionLocal()
    try:
        paciente = paciente_service.obtener_paciente(db, paciente_id)
        return Response(PacienteResponse.model_validate(paciente).model_dump())
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
    finally:
        db.close()

@extend_schema(
    summary="Actualizar paciente",
    description="Actualiza los datos de un paciente existente",
    request=PacienteUpdate,
    responses={200: PacienteResponse}
)
@api_view(['PUT'])
def actualizar_paciente(request, paciente_id):
    db = SessionLocal()
    try:
        datos = PacienteUpdate(**request.data)
        paciente = paciente_service.actualizar_paciente(db, paciente_id, datos)
        return Response(PacienteResponse.model_validate(paciente).model_dump())
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    finally:
        db.close()

@extend_schema(
    summary="Subir imagen radiográfica",
    description="Sube una imagen radiográfica y la asocia al paciente via Cloudinary CDN",
)
@api_view(['POST'])
def subir_imagen(request, paciente_id):
    db = SessionLocal()
    try:
        if 'imagen' not in request.FILES:
            return Response(
                {"error": "No se proporcionó ninguna imagen"},
                status=status.HTTP_400_BAD_REQUEST
            )
        archivo = request.FILES['imagen']
        paciente = paciente_service.subir_imagen(db, paciente_id, archivo)
        return Response(PacienteResponse.model_validate(paciente).model_dump())
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    finally:
        db.close()

@extend_schema(
    summary="Eliminar paciente",
    description="Elimina un paciente por su ID",
    responses={200: {"type": "object", "properties": {"mensaje": {"type": "string"}}}}
)
@api_view(['DELETE'])
def eliminar_paciente(request, paciente_id):
    db = SessionLocal()
    try:
        resultado = paciente_service.eliminar_paciente(db, paciente_id)
        return Response(resultado)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
    finally:
        db.close()

@extend_schema(
    summary="Obtener imagen segura",
    description="Retorna URL pública antes de las 23:59. Después, genera URL firmada con token de usuario y expiración configurable.",
    responses={200: {"type": "object", "properties": {"url": {"type": "string"}, "requires_signature": {"type": "boolean"}}}}
)
@api_view(['GET'])
def obtener_imagen_segura(request, paciente_id):
    # Usar el payload del JWT que puso el middleware
    user_payload = getattr(request, 'user_payload', None)
    if not user_payload:
        return Response({"error": "Autenticación requerida"}, status=status.HTTP_401_UNAUTHORIZED)
    db = SessionLocal()
    try:
        user_id = str(user_payload.get('id', 'unknown'))
        resultado = paciente_service.obtener_imagen_segura(db, paciente_id, user_id)
        return Response(resultado)
    except NotFound as e:
        return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
    except ValidationError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    finally:
        db.close()
        
urlpatterns = [
    path('pacientes/', listar_pacientes),
    path('pacientes/crear/', crear_paciente),
    path('pacientes/<int:paciente_id>/', obtener_paciente),
    path('pacientes/<int:paciente_id>/actualizar/', actualizar_paciente),
    path('pacientes/<int:paciente_id>/imagen/', subir_imagen),
    path('pacientes/<int:paciente_id>/eliminar/', eliminar_paciente),
    path('pacientes/<int:paciente_id>/imagen-segura/', obtener_imagen_segura),
]