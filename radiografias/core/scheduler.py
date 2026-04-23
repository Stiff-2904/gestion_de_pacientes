# radiografias/core/scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import cloudinary
import cloudinary.api
from radiografias.core.database import SessionLocal
from radiografias.models.paciente import Paciente
import logging

logger = logging.getLogger(__name__)

def ocultar_imagenes_del_dia():
    """
    Tarea que corre cada día a las 23:59.
    Cambia todas las imágenes a privadas en Cloudinary.
    """
    logger.info("Iniciando tarea de ocultamiento de imágenes...")
    db = SessionLocal()
    try:
        pacientes = db.query(Paciente).filter(
            Paciente.imagen_url.isnot(None)
        ).all()

        for paciente in pacientes:
            try:
                import re
                match = re.search(r"/upload/(?:v\d+/)?([^?]+)", paciente.imagen_url)
                if match:
                    public_id = match.group(1)
                    # Cambiar a privado en Cloudinary
                    cloudinary.api.update(public_id, access_mode="authenticated")
                    logger.info(f"Imagen ocultada: {public_id}")
            except Exception as e:
                logger.error(f"Error ocultando imagen de paciente {paciente.id}: {e}")

        logger.info(f"Tarea completada. {len(pacientes)} imágenes procesadas.")
    finally:
        db.close()

def iniciar_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        ocultar_imagenes_del_dia,
        CronTrigger(hour=23, minute=59),
        id="ocultar_imagenes",
        replace_existing=True
    )
    scheduler.start()
    logger.info("Scheduler iniciado. Tarea programada para las 23:59.")
    return scheduler