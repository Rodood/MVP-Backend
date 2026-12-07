from sqlalchemy import Column, String, Integer, DateTime, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from model import Base

class Usuario(Base):
    __tablename__ = 'usuario'

    id = Column("pk_usuario", Integer, primary_key=True, autoincrement=True)
    email = Column(String(140, collation="NOCASE"), unique=True, nullable=False)
    username = Column(String(140, collation="NOCASE"), unique=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    data_nascimento = Column(Date, nullable=False)

    contas = relationship("PossuiConta", back_populates="conta", 
                          cascade="all, delete-orphan")
    registros = relationship("Registro", back_populates="usuario_registrou", 
                             cascade="all, delete-orphan")

    def __init__(self, email:str, username:str, senha:str,
                 data_nascimento=None):
        self.email = email
        self.username = username
        self.senha_hash = senha
        self.data_nascimento = data_nascimento