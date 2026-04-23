from sqlalchemy.orm import Session
from radiografias.models.usuario import Usuario

class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_email(self, email: str):
        return self.db.query(Usuario).filter(Usuario.email == email).first()

    def create_user(self, nombre: str, email: str):
        nuevo_usuario = Usuario(nombre=nombre, email=email)
        self.db.add(nuevo_usuario)
        self.db.commit()
        self.db.refresh(nuevo_usuario)
        return nuevo_usuario