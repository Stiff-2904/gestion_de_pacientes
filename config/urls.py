from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from radiografias.routers.paciente_router import obtener_imagen_segura

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/', include('radiografias.routers.paciente_router')),
    path('api/', include('radiografias.routers.auth_router')),
    path('pacientes/<int:paciente_id>/imagen-segura/', obtener_imagen_segura),
]