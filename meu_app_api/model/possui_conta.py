from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship

from model import Base

class PossuiConta(Base):
    __tablename__ = 'possui_conta'

    usuario_id = Column(Integer, ForeignKey("usuario.pk_usuario", ondelete="CASCADE"), 
                        nullable=False, primary_key=True)
    plataforma_id = Column(Integer, ForeignKey("plataforma.pk_plataforma"), 
                           nullable=False, primary_key=True)
    nome_conta = Column(String(140), nullable=False)

    plataforma_conta = relationship("Plataforma", back_populates="contas")
    conta = relationship("Usuario", back_populates="contas")

    def __init__(self, nome_conta:str):
        self.nome_conta = nome_conta