from sqlalchemy_utils import database_exists, create_database
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from sqlalchemy import event
import os

from model.base import Base
from model.desenvolvedora import Desenvolvedora
from model.genero import Genero
from model.jogo import Jogo
from model.plataforma import Plataforma
from model.usuario import Usuario
from model.jogo_plataforma import JogoPlataforma
from model.possui_conta import PossuiConta
from model.jogo_genero import JogoGenero
from model.registro import Registro

db_path = "database/"
if not os.path.exists(db_path):
    os.makedirs(db_path)

db_url = 'sqlite:///%s/db.sqlite3' % db_path

engine = create_engine(db_url, echo=False)

Session = sessionmaker(bind=engine)

if not database_exists(engine.url):
    create_database(engine.url)

@event.listens_for(engine, "connect")
def ativar_fk(conexao, _):
    conexao.execute("PRAGMA foreign_keys=ON")

Base.metadata.create_all(engine)