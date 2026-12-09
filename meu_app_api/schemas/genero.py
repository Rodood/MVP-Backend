from pydantic import BaseModel

class GeneroSchema(BaseModel):
    id: int = 1
    nome: str = "Aventura"