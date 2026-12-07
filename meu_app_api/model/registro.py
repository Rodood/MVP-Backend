from sqlalchemy import Column, String, Text, Integer, DateTime, Date, ForeignKey
from sqlalchemy import UniqueConstraint, CheckConstraint, ForeignKeyConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from model import Base

class Registro(Base):
    __tablename__ = 'registro'

    id = Column("pk_registro", Integer, primary_key=True, autoincrement=True)

    usuario_id = Column(Integer, ForeignKey("usuario.pk_usuario", ondelete="CASCADE"), 
                        nullable=False)
    jogo_id = Column(Integer, ForeignKey("jogo.pk_jogo"), nullable=False)
    plataforma_id = Column(Integer, ForeignKey("plataforma.pk_plataforma"), 
                           nullable=False)
    
    status = Column(String(140), nullable=False, default='quero_jogar')
    nota = Column(Integer)
    review = Column(Text)
    data_inicio = Column(Date)
    data_fim = Column(Date)

    jogo_registrado = relationship("Jogo", back_populates="registros")
    plataforma_registrada = relationship("Plataforma", back_populates="registros")
    usuario_registrou = relationship("Usuario", back_populates="registros")

    __table_args__ = (
        # o mesmo usuário não pode repetir um mesmo jogo e plataforma
        UniqueConstraint("usuario_id", "jogo_id", "plataforma_id"),

        # valores permitidos
        CheckConstraint(
            "status IN ('quero_jogar', 'jogarei_depois', 'jogando', 'joguei', "
            "'zerei', 'aposentei', 'guardei', 'abandonei')", 
            name="ck_registro_status"
        ),
        CheckConstraint(
            "nota IS NULL OR (nota BETWEEN 0 AND 10)",
            name="ck_registro_nota"
        ),
        CheckConstraint(
            "data_inicio IS NULL OR data_fim IS NULL OR data_fim >= data_inicio",
            name="ck_registro_datas"
        ),

        # a plataforma de registro precisa ser uma das plataformas do jogo
        ForeignKeyConstraint(
            ["jogo_id", "plataforma_id"],
            ["jogo_plataforma.jogo_id", "jogo_plataforma.plataforma_id"],
            ondelete="CASCADE"
        ),
    )

    def __init__(self, status:str, nota:int, review:str, data_inicio=None,
                 data_fim=None):
        self.status = status
        self.nota = nota
        self.review = review
        self.data_inicio = data_inicio
        self.data_fim = data_fim


