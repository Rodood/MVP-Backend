from sqlalchemy import Column, String, Integer, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from model import Base

class Jogo(Base):
    __tablename__ = 'jogo'

    id = Column("pk_jogo", Integer, primary_key=True, autoincrement=True)
    nome = Column(String(140), nullable=False)
    data_lancamento = Column(Date)
    descricao = Column(String(140))
    desenvolvedora_id = Column(Integer, ForeignKey("desenvolvedora.pk_desenvolvedora"), 
                               nullable=False)
    
    desenvolvedora = relationship("Desenvolvedora", back_populates="jogos")
    generos = relationship("Genero", secondary="jogo_genero", back_populates="jogos")
    plataformas = relationship("Plataforma", secondary="jogo_plataforma", 
                               back_populates="jogos")
    registros = relationship("Registro", back_populates="jogo_registrado")

    def __init__(self, nome:str, descricao:str, data_lancamento=None):
        self.nome = nome
        self.data_lancamento = data_lancamento
        self.descricao = descricao
