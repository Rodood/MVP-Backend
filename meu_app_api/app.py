from flask_openapi3 import OpenAPI, Info, Tag
from flask import redirect

from sqlalchemy.exc import IntegrityError

from model import Session, Jogo, Genero, Plataforma
from logger import logger
from schemas import *
from flask_cors import CORS

info = Info(title="Minha API", version="0.1.0")
app = OpenAPI(__name__, info=info)
CORS(app)

# tags
home_tag = Tag(name="Documentação", description="Seleção de documentação: Swagger, Redoc ou RapiDoc")
jogo_tag = Tag(name="Jogo", description="Visualização de jogos à base")

@app.get('/', tags=[home_tag])
def home():
    return redirect('/openapi')


@app.get('/jogos', tags=[jogo_tag],
         responses={"200": ListagemJogosSchema})
def get_jogos(query: JogoBuscaSchema):
    """Lista os jogos cadastrados, com filtros opcionais
    
    Sem filtro devolve todos os jogos. Os filtros podem ser combinados.
    O jogo precisa atender a todos os filtros informados.
    
    - nome: busca parcial do nome, sem diferença entre minúscula e maiúscula
    - genero: busca parcial do nome de um dos gêneros que o jogo possui
    - plataforma: busca parcial do nome da plataforma em que o jogo pode ser jogado
    
    Retorna uma lista vazia se nenhum jogo combinar com os filtros.
    """

    logger.debug(f"Coletando jogos")

    jogo_nome = query.nome
    jogo_genero = query.genero
    jogo_plataforma = query.plataforma
    
    session = Session()

    try:
        consulta = session.query(Jogo)

        if jogo_nome:
            consulta = consulta.filter(Jogo.nome.icontains(jogo_nome))
    
        if jogo_genero:
            consulta = consulta.filter(Jogo.generos.any(Genero.nome.icontains(jogo_genero)))

        if jogo_plataforma:
            consulta = consulta.filter(Jogo.plataformas.any(Plataforma.nome.icontains(jogo_plataforma)))

        jogos = consulta.all()
        if not jogos:
            return {"jogos": []}, 200
        
        logger.debug(f"%d jogos encontrados" % len(jogos))
        return apresenta_jogos(jogos), 200
    finally:
        session.close()

    

@app.get('/jogos/<int:id>', tags=[jogo_tag],
         responses={"200": JogoViewSchemaDetailed, "404": ErrorSchema})
def get_jogo(path: JogoId):
    """Faz a busca de um Jogo a partir do id dele
    
    Retorna uma representação do jogo de forma detalhada.
    """

    jogo_id = path.id
    logger.debug(f"Coletando dados sobre jogo #{jogo_id}")

    session = Session()

    try:
        jogo = session.query(Jogo).filter(Jogo.id == jogo_id).first()
        if not jogo:
            error_msg = "Jogo não encontrado na base"
            logger.warning(f"Erro ao buscar jogo '{jogo_id}', {error_msg}")
            return {"message": error_msg}, 404
        logger.debug(f"Jogo encontrado: '{jogo.id}'")
        return apresenta_jogo(jogo), 200
    finally:
        session.close()
