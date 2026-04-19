from pydantic import BaseModel

# ESTO ES LO QUE FALTA: La estructura de entrada
class LoginRequest(BaseModel):
    token: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    email: str
    nombre: str

    class Config:
        from_attributes = True