from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date
from model import Plataforma

from schemas.utils import formatar_data_iso

class PlataformaSchema(BaseModel):
    id: int = 1
    nome: str = "Nintendo Switch"
    data_lancamento: Optional[date] = date(2017, 3, 3)


class PlataformaBuscaSchema(BaseModel):
    nome: Optional[str] = Field(default=None, json_schema_extra={"example": "PlayStation 5"})


class ListagemPlataformasSchema(BaseModel):
    plataformas:List[PlataformaSchema]


def apresenta_plataformas(plataformas: List[Plataforma]):
    result = []
    for plataforma in plataformas:
        result.append({
            "id": plataforma.id,
            "nome": plataforma.nome,
            "data_lancamento": formatar_data_iso(plataforma.data_lancamento)
        })

    return {"plataformas": result}
