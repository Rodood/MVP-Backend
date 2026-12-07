from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from model import Base

class Genero(Base):
    __tablename__ = 'genero'

    id = Column("pk_genero", Integer, primary_key=True, autoincrement=True)
    nome = Column(String(140), nullable=False, unique=True)
    
    jogos = relationship("Jogo", secondary="jogo_genero", back_populates="generos")

    def __init__(self, nome:str):
        self.nome = nome