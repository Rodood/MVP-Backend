from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date
from model.registro import Registro

from schemas import UsuarioIdentificacao
from schemas import JogoViewSchema
from schemas import PlataformaSchema
from schemas.utils import formatar_data_iso

STATUS_VALIDOS = ["quero_jogar", "jogarei_depois", "jogando", "joguei",
            "zerei", "aposentei", "guardei", "abandonei"]

class RegistroCriaSchema(BaseModel):
    jogo_id: int = Field(json_schema_extra={"example": "1"})
    plataforma_id: int = Field(json_schema_extra={"example": "1"})
    status: Optional[str] = Field(default="quero_jogar")
    nota: Optional[int] = Field(default=None, json_schema_extra={"example": "7"})
    review: Optional[str] = Field(default=None, json_schema_extra={"example": "Gostei do jogo"})
    data_inicio: Optional[date] = Field(default=None, examples=["2018-01-25"])
    data_fim: Optional[date] = Field(default=None, examples=["2018-02-10"])


class RegistroModificaSchema(BaseModel):
    status: Optional[str] = Field(default=None, json_schema_extra={"example": "jogando"})
    nota: Optional[int] = Field(default=None, json_schema_extra={"example": "7"})
    review: Optional[str] = Field(default=None, json_schema_extra={"example": "Gostei do jogo"})
    data_inicio: Optional[date] = Field(default=None, examples=["2018-01-25"])
    data_fim: Optional[date] = Field(default=None, examples=["2018-02-10"])


class RegistroId(BaseModel):
    id: int


class RegistroBuscaSchema(UsuarioIdentificacao):
    status: Optional[str] = Field(default=None)


class RegistroViewSchema(BaseModel):
    id: int = Field(json_schema_extra={"example": "1"})
    jogo: JogoViewSchema
    plataforma: PlataformaSchema
    status: str = Field(json_schema_extra={"example": "jogando"})
    nota: Optional[int] = Field(default=None, json_schema_extra={"example": "7"})
    review: Optional[str] = Field(default=None, json_schema_extra={"example": "Gostei do jogo"})
    data_inicio: Optional[date] = Field(default=None, examples=["2018-01-25"])
    data_fim: Optional[date] = Field(default=None, examples=["2018-02-10"])


class ListagemRegistrosSchema(BaseModel):
    registros:List[RegistroViewSchema]


class RegistroDelSchema(BaseModel):
    message: str
    id: int


def apresenta_registros(registros: List[Registro]):
    result = []
    for registro in registros:
        result.append({
            "id": registro.id,
            "jogo": {"id":registro.jogo_registrado.id, 
                    "nome":registro.jogo_registrado.nome,
                    "data_lancamento":formatar_data_iso(
                            registro.jogo_registrado.data_lancamento
                            )},
            "plataforma": {"id":registro.plataforma_registrada.id,
                        "nome":registro.plataforma_registrada.nome,
                        "data_lancamento":formatar_data_iso(
                                registro.jogo_registrado.data_lancamento
                                )},
            "status": registro.status,
            "nota": registro.nota,
            "review": registro.review,
            "data_inicio": formatar_data_iso(registro.data_inicio),
            "data_fim": formatar_data_iso(registro.data_fim),
        })
    
    return {"registros": result}


def apresenta_registro(registro: Registro):
    return {
        "id": registro.id,
        "jogo": {"id":registro.jogo_registrado.id, 
                "nome":registro.jogo_registrado.nome,
                "data_lancamento":formatar_data_iso(
                    registro.jogo_registrado.data_lancamento
                    )},
        "plataforma": {"id":registro.plataforma_registrada.id,
                    "nome":registro.plataforma_registrada.nome,
                    "data_lancamento":formatar_data_iso(
                        registro.plataforma_registrada.data_lancamento
                        )},
        "status": registro.status,
        "nota": registro.nota,
        "review": registro.review,
        "data_inicio": formatar_data_iso(registro.data_inicio),
        "data_fim": formatar_data_iso(registro.data_fim),
    }


def validar_registro(status="quero_jogar", nota=None, data_inicio=None,
                     data_fim=None):
    if status is not None and status not in STATUS_VALIDOS:
        return "Status inválido"
    if nota is not None and not 0 <= nota <= 10:
        return "Só são válidas notas de 0 a 10"
    if data_inicio is not None and data_inicio > date.today():
        return "Data de início inválida"
    if data_inicio is not None and data_fim is not None and data_fim < data_inicio:
        return "Data de fim inválida. Não pode vir antes da data de início."
    if data_fim is not None and data_fim > date.today():
        return "Data de fim inválida. Não pode vir depois de hoje."
    return None