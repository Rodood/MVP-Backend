from pydantic import BaseModel, Field
from typing import List, Optional
from model import Genero

class GeneroSchema(BaseModel):
    id: int = 1
    nome: str = "Aventura"


class GeneroBuscaSchema(BaseModel):
    nome: Optional[str] = Field(default=None, json_schema_extra={"example": "Aventura"})


class ListagemGenerosSchema(BaseModel):
    generos:List[GeneroSchema]


def apresenta_generos(generos: List[Genero]):
    result = []
    for genero in generos:
        result.append({
            "id": genero.id,
            "nome": genero.nome,
        })

    return {"generos": result}