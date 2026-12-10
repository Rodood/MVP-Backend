from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from model.jogo import Jogo

from schemas import GeneroSchema
from schemas import PlataformaSchema

class JogoViewSchema(BaseModel):
    id: int = 1
    nome: str = "Celeste"
    data_lancamento: Optional[date] = Field(default=None, examples=["2018-01-25"])

class JogoViewSchemaDetailed(JogoViewSchema):
    descricao: Optional[str] = "Jogo de plataforma que acompanha a jornada"
    desenvolvedora: str = "Maddy Makes Games" 
    generos: List[GeneroSchema]
    plataformas: List[PlataformaSchema]

class JogoBuscaSchema(BaseModel):
    nome: Optional[str] = Field(default=None, json_schema_extra={"example": "Zelda"})
    genero: Optional[str] = Field(default=None, json_schema_extra={"example": "Aventura"})
    plataforma: Optional[str] = Field(default=None, json_schema_extra={"example": "Nintendo Switch"})

class JogoId(BaseModel):
    id: int

class ListagemJogosSchema(BaseModel):
    jogos:List[JogoViewSchema]

def apresenta_jogos(jogos: List[Jogo]):
    result = []
    for jogo in jogos:
        result.append({
            "id": jogo.id,
            "nome": jogo.nome,
            "data_lancamento": formatar_data_iso(jogo.data_lancamento),
        })

    return {"jogos": result}

def apresenta_jogo(jogo: Jogo):
    return {
        "id": jogo.id,
        "nome": jogo.nome,
        "data_lancamento": formatar_data_iso(jogo.data_lancamento),
        "descricao": jogo.descricao,
        "desenvolvedora": jogo.desenvolvedora.nome,
        "generos": [{"id": g.id, "nome": g.nome} for g in jogo.generos],
        "plataformas": [{"id": p.id, "nome": p.nome, 
                         "data_lancamento": formatar_data_iso(p.data_lancamento)} 
                         for p in jogo.plataformas]
    }

def formatar_data_iso(valor: Optional[date | datetime]) -> Optional[str]:
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    return valor.isoformat()