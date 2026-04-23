# radiografias/apps.py
from django.apps import AppConfig

class RadiografiasConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'radiografias'

    def ready(self):
        from radiografias.core.scheduler import iniciar_scheduler
        iniciar_scheduler()