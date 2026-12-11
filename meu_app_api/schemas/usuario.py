from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from model.usuario import Usuario
import re

PADRAO_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

class UsuarioSchema(BaseModel):
    id: int = Field(json_schema_extra={"example": "1"})
    email: str = Field(json_schema_extra={"example": "abc@def.com"})
    username: str = Field(json_schema_extra={"example": "joao123"})
    data_nascimento: date = Field(json_schema_extra={"example": "1999-01-01"})


class UsuarioCadastroSchema(BaseModel):
    email: str = Field(json_schema_extra={"example": "abc@def.com"})
    username: str = Field(json_schema_extra={"example": "joao123"})
    data_nascimento: date = Field(json_schema_extra={"example": "1999-01-01"})
    senha: str = Field(json_schema_extra={"example": "1234"})


class UsuarioLoginSchema(BaseModel):
    email: str = Field(json_schema_extra={"example": "abc@def.com"})
    senha: str = Field(json_schema_extra={"example": "1234"})


class UsuarioId(BaseModel):
    id: int = Field(json_schema_extra={"example": "1"})


class UsuarioIdentificacao(BaseModel):
    usuario_id: int = Field(json_schema_extra={"example": "1"})


class UsuarioModificacaoSchema(BaseModel):
    email: Optional[str] = Field(default=None, json_schema_extra={"example": "abc@def.com"})
    username: Optional[str] = Field(default=None, json_schema_extra={"example": "joao123"})
    data_nascimento: Optional[date] = Field(default=None, json_schema_extra={"example": "1999-01-01"})
    senha: Optional[str] = Field(default=None, json_schema_extra={"example": "1234"})


class UsuarioDelSchema(BaseModel):
    message: str
    nome: str

def apresenta_usuario(usuario: Usuario):
    return {
        "id": usuario.id,
        "email": usuario.email,
        "username": usuario.username,
        "data_nascimento": formatar_data_iso(usuario.data_nascimento),
    }


def formatar_data_iso(valor: Optional[date | datetime]) -> Optional[str]:
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    return valor.isoformat()

def validar_usuario(email=None, username=None, senha=None, data_nascimento=None):
    if email is not None and (len(email) > 140 or not PADRAO_EMAIL.match(
        email.strip())):
        return "Email inválido"
    if username is not None and not 3 <= len(username.strip()) <= 18:
        return "Username tem que estar entre 3 e 18 caracteres"
    if senha is not None and len(senha) < 6:
        return "Senha muito curta"
    if data_nascimento is not None and data_nascimento > date.today():
        return "Data de nascimento inválida"
    return None