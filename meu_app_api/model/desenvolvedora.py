from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from model import Base

class Desenvolvedora(Base):
    __tablename__ = 'desenvolvedora'

    id = Column("pk_desenvolvedora", Integer, primary_key=True, autoincrement=True)
    nome = Column(String(140), nullable=False, unique=True)
    descricao = Column(String(140))
    
    jogos = relationship("Jogo", back_populates="desenvolvedora")

    def __init__(self, nome:str, descricao:str):
        self.nome = nome
        self.descricao = descricao