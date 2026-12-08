from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from model.jogo import Jogo

class JogoViewSchema(BaseModel):
    id: int = 1
    nome: str = "Celeste"
    data_lancamento: Optional[date] = Field(default=None, examples=[date(2018-1-25)])

class JogoViewSchemaDetailed(JogoViewSchema):
    descricao: Optional[str] = "Jogo de plataforma que acompanha a jornada"
    # mudar para pegar do Schema de cada depois de criar, idealmente como lista
    desenvolvedora: str = "Maddy Makes Games" 
    generos: str = "Plataforma"
    plataformas: str = "PC"

class JogoBuscaSchema(BaseModel):
    nome: Optional[str] = Field(default=None, examples=["Zelda"])
    genero: Optional[str] = Field(default=None, examples=["Aventura"])
    plataforma: Optional[str] = Field(default=None, examples=["Nintendo Switch"])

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
        "generos": [{"genero": g.nome} for g in jogo.generos],
        "plataformas": [{"plataforma": p.nome} for p in jogo.plataformas]
    }

def formatar_data_iso(valor: Optional[date | datetime]) -> Optional[str]:
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    return valor.isoformat()