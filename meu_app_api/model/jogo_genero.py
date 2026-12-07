from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from typing import Union

from model import Base

class JogoGenero(Base):
    __tablename__ = 'jogo_genero'

    jogo_id = Column(Integer, ForeignKey("jogo.pk_jogo"), nullable=False, 
                     primary_key=True)
    genero_id = Column(Integer, ForeignKey("genero.pk_genero"), nullable=False,
                       primary_key=True)

