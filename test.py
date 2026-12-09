from pydantic import BaseModel

class Usuario(BaseModel):
    id: int
    nombre: str
    activo: bool = True

u = Usuario(id="42", nombre="Ana")
print(u.id, u.activo)  # 42 True