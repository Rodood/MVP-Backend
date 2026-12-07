from sqlalchemy import Column, String, Integer, DateTime, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from model import Base

class Plataforma(Base):
    __tablename__ = 'plataforma'

    id = Column("pk_plataforma", Integer, primary_key=True, autoincrement=True)
    nome = Column(String(140), unique=True, nullable=False)
    data_lancamento = Column(Date)

    jogos = relationship("Jogo", secondary="jogo_plataforma", back_populates="plataformas")
    contas = relationship("PossuiConta", back_populates="plataforma_conta")
    registros = relationship("Registro", back_populates="plataforma_registrada")

    def __init__(self, nome: str, data_lancamento=None):
        self.nome = nome
        self.data_lancamento = data_lancamento