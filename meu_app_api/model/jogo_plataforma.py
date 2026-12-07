from sqlalchemy import Column, Integer, ForeignKey

from model import Base

class JogoPlataforma(Base):
    __tablename__ = 'jogo_plataforma'

    jogo_id = Column(Integer, ForeignKey("jogo.pk_jogo"), nullable=False, primary_key=True)
    plataforma_id = Column(Integer, ForeignKey("plataforma.pk_plataforma"), 
                           nullable=False, primary_key=True)

