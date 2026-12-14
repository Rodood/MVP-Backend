from flask_openapi3 import OpenAPI, Info, Tag
from flask import redirect

from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash
from model import Session, Jogo, Genero, Plataforma, Usuario, Registro
from logger import logger
from schemas import *
from flask_cors import CORS

info = Info(title="Minha API", version="0.1.0")
app = OpenAPI(__name__, info=info)
CORS(app)

# tags
home_tag = Tag(name="Documentação", description="Seleção de documentação: Swagger, Redoc ou RapiDoc")
jogo_tag = Tag(name="Jogo", description="Visualização de jogos à base")
usuario_tag = Tag(name="Usuario", description="Visualização e gerenciamento de usuários")
genero_tag = Tag(name="Genero", description="Filtra os generos cadastrados")
plataforma_tag = Tag(name="Plataforma", description="Filtra as plataformas cadastradas")
registro_tag = Tag(name="Registro", description="Cria e gerencia os registros dos usuários")

@app.get('/', tags=[home_tag])
def home():
    return redirect('/openapi')

# region Jogos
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
#endregion

# region Usuario
@app.post('/usuarios', tags=[usuario_tag],
          responses={"201": UsuarioSchema, "409": ErrorSchema, "400": ErrorSchema,
                     "422": ErrorSchema})
def cadastra_usuario(body: UsuarioCadastroSchema):
    """Cria um novo usuário no banco de dados
    
    Cadastra um novo usuário, com username, email e senha no banco
    """
    erro = validar_usuario(body.email, body.username, body.senha, body.data_nascimento)
    if erro:
        logger.warning(f"Cadastro recusado: {erro}")
        return {"message": erro}, 422
    
    senha=generate_password_hash(body.senha)
    usuario = Usuario(
        email=body.email.strip(),
        username=body.username.strip(),
        senha=senha,
        data_nascimento=body.data_nascimento
    )
    logger.debug(f"Adicionando usuario de nome: '{usuario.username}'")

    session = Session()
    try:
        session.add(usuario)

        session.commit()
        logger.debug(f"Adicionado usuario de nome: '{usuario.username}'")
        return apresenta_usuario(usuario), 201
    
    except IntegrityError as e:
        error_msg = "Username ou email já cadastrado"
        logger.warning(f"Erro ao adicionar usuario '{usuario.username}', {error_msg}")
        session.rollback()
        return {"message": error_msg}, 409

    except Exception as e:
        error_msg = "Não foi possível cadastrar"
        logger.warning(f"Erro ao adicionar usuario '{usuario.username}', {error_msg}")
        return {"message": error_msg}, 400

    finally:
        session.close()



@app.post('/login', tags=[usuario_tag],
          responses={"200": UsuarioSchema, "400": ErrorSchema, "401": ErrorSchema})
def login_usuario(body: UsuarioLoginSchema):
    """Coloca uma conta de usuario no site
    
    confere email e senha e devolve os dados do usuário
    """
    logger.debug(f"Entrando como usuário de email: {body.email}")

    session = Session()
    try:

        cliente = session.query(Usuario).filter(Usuario.email==body.email).first()

        if cliente is None or not check_password_hash(cliente.senha_hash, body.senha):
            error_msg = "E-mail ou senha incorretos"
            logger.warning(f"{error_msg}")
            return{"message": error_msg}, 401
        
        return apresenta_usuario(cliente), 200

    except Exception as e:
        error_msg = "Algo deu errado"
        logger.warning(f"Erro ao encontrar o email '{body.email}', {error_msg}")
        return {"message": error_msg}, 400

    finally:
        session.close()



@app.patch('/usuarios/<int:id>', tags=[usuario_tag],
           responses={"200": UsuarioSchema, "403": ErrorSchema,
                      "404": ErrorSchema, "409": ErrorSchema, "422": ErrorSchema})
def atualiza_usuario(path: UsuarioId, query: UsuarioIdentificacao, 
                     body: UsuarioModificacaoSchema):
    """Atualiza os dados da conta do usuário.
    
    Modifica as informações da conta do usuário, permitindo:
    troca de email, username e outras informações."""
    
    if path.id != query.usuario_id:
        error_msg = "Usuario sem permissão"
        logger.warning(f"Usuário sem permissão de modificar {error_msg}")
        return {"message": error_msg}, 403

    erro = validar_usuario(body.email, body.username, body.senha, body.data_nascimento)
    if erro:
        logger.warning(f"Cadastro recusado: {erro}")
        return {"message": erro}, 422
    
    session = Session()
    try:
        usuario = session.query(Usuario).filter(Usuario.id == path.id).first()
        if not usuario:
            error_msg = "Usuario não encontrado"
            logger.warning(f"Id do usuario não encontrada{error_msg}")
            return {"message": error_msg}, 404

        if body.email is not None:
            usuario.email = body.email.strip()
        if body.username is not None:
            usuario.username = body.username.strip()
        if body.data_nascimento is not None:
            usuario.data_nascimento = body.data_nascimento
        if body.senha is not None:
            usuario.senha_hash = generate_password_hash(body.senha)

        session.commit()
        return apresenta_usuario(usuario), 200

    except IntegrityError:
        session.rollback()
        error_msg = "Uma das informações já está em uso"
        logger.warning(f"{error_msg}")    
        return {"message": error_msg}, 409
    finally:
        session.close()


@app.delete('/usuarios/<int:id>', tags=[usuario_tag],
            responses={"200": UsuarioDelSchema, "403": ErrorSchema,
                       "404": ErrorSchema})
def del_usuario(path: UsuarioId, query:UsuarioIdentificacao):
    """Deleta um usuário a partir da id informada
    
    Retorna uma mensagem de confirmação da remoção.
    Foi feito por meio de id para poder permitir que apenas o dono da conta possa deletar ela.
    """
    if path.id != query.usuario_id:
        error_msg = "Usuario sem permissão"
        logger.warning(f"Usuário sem permissão de deletar {error_msg}")
        return {"message": error_msg}, 403

    logger.debug(f"Deletando dados do usuario de id: #{path.id}")

    session = Session()

    try:
        usuario = session.query(Usuario).filter(Usuario.id == path.id).first()
        if not usuario:
            error_msg = "Usuario não encontrado na base."
            logger.warning(f"Erro ao deletar usuário #'{path.id}', {error_msg}")
            return {"message": error_msg}, 404
        nome = usuario.username
        session.delete(usuario)
        session.commit()
        logger.debug(f"Deletado usuário #{path.id}")
        return {"message": "Usuario removido", "nome": nome}, 200
    finally:
        session.close()
#endregion

#region Generos&Plataformas
@app.get('/generos', tags=[genero_tag],
         responses={"200": ListagemGenerosSchema})
def get_generos(query: GeneroBuscaSchema):
    """Lista os generos existentes de jogos
    
    Lista os generos cadastrados, com filtro opcional por nome
    """
    logger.debug(f"Coletando generos")

    genero_nome = query.nome
    
    session = Session()

    try:
        consulta = session.query(Genero)

        if genero_nome:
            consulta = consulta.filter(Genero.nome.icontains(genero_nome))

        consulta = consulta.order_by(Genero.nome)
        generos = consulta.all()
        if not generos:
            return {"generos": []}, 200
        
        logger.debug(f"%d generos encontrados" % len(generos))
        return apresenta_generos(generos), 200
    finally:
        session.close()


@app.get('/plataformas', tags=[plataforma_tag],
         responses={"200": ListagemPlataformasSchema})
def get_plataformas(query: PlataformaBuscaSchema):
    """Lista as plataformas existentes de jogos
    
    Lista as plataformas cadastradas, com um filtro adicional por nome.
    """
    logger.debug(f"Coletando plataformas")

    plataforma_nome = query.nome
    
    session = Session()

    try:
        consulta = session.query(Plataforma)

        if plataforma_nome:
            consulta = consulta.filter(Plataforma.nome.icontains(plataforma_nome))

        consulta = consulta.order_by(Plataforma.nome)
        plataformas = consulta.all()
        if not plataformas:
            return {"plataformas": []}, 200
        
        logger.debug(f"%d plataformas encontrados" % len(plataformas))
        return apresenta_plataformas(plataformas), 200
    finally:
        session.close()

#endregion

#region Registro
@app.post('/registros', tags=[registro_tag],
          responses={"201": RegistroViewSchema, "400": ErrorSchema, "404": ErrorSchema,
                     "409": ErrorSchema, "422": ErrorSchema})
def cria_registro(query:UsuarioIdentificacao, body:RegistroCriaSchema):
    """Cria um novo registro do usuário no banco de dados
    
    Identifica o usuário que está tentando criar um registro.
    Permite que ele adicione uma avaliação e pensamentos de um jogo na conta.
    A plataforma precisa ser do jogo.
    O mesmo usuário não pode criar um mesmo registro do mesmo jogo e plataforma.
    """

    erro = validar_registro(body.status, body.nota, body.data_inicio, body.data_fim)
    if erro:
        logger.warning(f"Registro recusado: {erro}")
        return{"message": erro}, 422

    logger.debug(f"Criando registro...")
    registro = Registro(
        status=body.status,
        nota=body.nota,
        review=body.review,
        data_inicio=body.data_inicio,
        data_fim=body.data_fim
    )

    session = Session()
    try:
        usuario = session.query(Usuario).filter(Usuario.id == query.usuario_id).first()
        if not usuario:
            error_msg = "Usuário não identificado"
            logger.warning(f"Não foi encontrada a id no banco: {error_msg}")
            return {"message": error_msg}, 404

        jogo_existe = session.query(Jogo).filter(Jogo.id == body.jogo_id).first()
        if jogo_existe is None:
            error_msg = "Jogo não identificado"
            logger.warning(f"Não foi encontrada a id no banco: {error_msg}")
            return {"message": error_msg}, 404

        plataformas_ids =  [p.id for p in jogo_existe.plataformas]
        if body.plataforma_id not in plataformas_ids:
            error_msg = "Jogo não pertence a plataforma"
            logger.warning(f"Não foi encontrada a id no banco: {error_msg}")
            return {"message": error_msg}, 400

        registro.usuario_id = usuario.id
        registro.jogo_id = jogo_existe.id
        registro.plataforma_id = body.plataforma_id
        session.add(registro)

        session.commit()
        logger.debug(f"Registro criado com sucesso!")
        return apresenta_registro(registro), 201
    except IntegrityError as e:
        error_msg = "Esse registro já foi feito por esse usuário"
        logger.warning(f"Erro ao adicionar registro: {error_msg}")
        session.rollback()
        return {"message": error_msg}, 409
    finally:
        session.close()


@app.get('/registros', tags=[registro_tag],
         responses={"200": ListagemRegistrosSchema, "422": ErrorSchema})
def get_registros(query: RegistroBuscaSchema):
    """Lista os registros criados pelo usuário
    
    Retorna os registros com o mais recente primeiro.
    Retorna uma lista vazia se não identificar o usuário.
    Pode ser aplicado também um filtro dos status para separar os jogos do usuário por categoria.
    """
    erro = validar_registro(query.status)
    if erro:
        logger.warning(f"Registro recusado: {erro}")
        return{"message": erro}, 422

    logger.debug(f"Coletando registros")
    
    registro_usuario = query.usuario_id
    status = query.status

    session = Session()

    try:
        consulta = session.query(Registro).filter(Registro.usuario_id == registro_usuario)
        
        if status:
            consulta = consulta.filter(Registro.status == status)

        consulta = consulta.order_by(Registro.id.desc())
        registros = consulta.all()
        if not registros:
            return {"registros": []}, 200

        logger.debug(f"%d registros encontrados" % len(registros))
        return apresenta_registros(registros), 200
    finally:
        session.close()


@app.patch('/registros/<int:id>', tags=[registro_tag],
           responses={"200": RegistroViewSchema, "403": ErrorSchema, 
                      "404": ErrorSchema, "422": ErrorSchema})
def modifica_registro(path: RegistroId, query: UsuarioIdentificacao, 
                      body:RegistroModificaSchema):
    """Modifica o registro criado pelo usuário
    
    Verifica se o registro existe e se o usuário pode modificar ele.
    Caso possa, modifica os valores do registro para condizer com as novas informações
    """
    session = Session()
    try:
        registro = session.query(Registro).filter(Registro.id == path.id).first()

        if not registro:
            error_msg = "Registro não encontrado"
            logger.warning(f"Id do registro não encontrada{error_msg}")
            return {"message": error_msg}, 404

        if registro.usuario_id != query.usuario_id:
            error_msg = "Usuário sem permissão"
            logger.warning(f"Usuário realizando requisição não criou o registro{error_msg}")
            return {"message": error_msg}, 403

        if body.status is not None:
            registro.status = body.status
        if body.nota is not None:
            registro.nota = body.nota
        if body.data_inicio is not None:
            registro.data_inicio = body.data_inicio
        if body.data_fim is not None:
            registro.data_fim = body.data_fim

        if body.review is not None:
            registro.review = body.review.strip()

        erro = validar_registro(registro.status, registro.nota, registro.data_inicio, registro.data_fim)
        if erro:
            logger.warning(f"Registro recusado: {erro}")
            return{"message": erro}, 422

        session.commit()
        return apresenta_registro(registro), 200
    finally:
        session.close()
    

@app.delete('/registros/<int:id>', tags=[registro_tag],
            responses={"200": RegistroDelSchema, "403": ErrorSchema, "404": ErrorSchema})
def delete_registro(path: RegistroId, query:UsuarioIdentificacao):
    """Deleta o registro do usuário
    
    Verifica se o usuário requisitando é dono do registro.
    Caso seja e o registro exista, deleta ele do banco de dados.
    """
    logger.debug(f"Deletando o registro de id: #{path.id}")

    session = Session()
    try:
        registro = session.query(Registro).filter(Registro.id == path.id).first()
        if not registro:
            error_msg = "Registro não encontrado"
            logger.warning(f"Id do registro não encontrada{error_msg}")
            return {"message": error_msg}, 404
        
        if registro.usuario_id != query.usuario_id:
            error_msg = "Usuário sem permissão"
            logger.warning(f"Usuário realizando requisição não criou o registro{error_msg}")
            return {"message": error_msg}, 403

        session.delete(registro)
        session.commit()
        logger.debug(f"Deletado registro #{path.id}")
        return {"message": "Registro deletado", "id": path.id}, 200
    finally:
        session.close()

#endregion
