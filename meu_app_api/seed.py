"""Popula o banco com os dados iniciais (catálogo + usuário de demonstração).

Pode ser executado mais de uma vez: o que já existe não é duplicado.
Execute a partir da pasta raiz do projeto (a que contém a pasta model/):

    python seed.py
"""
from datetime import date

from model import (Session, Desenvolvedora, Genero, Plataforma, Jogo,
                   Usuario, PossuiConta, Registro)

from werkzeug.security import generate_password_hash


# ---------------------------------------------------------------------
# Dados (equivalentes aos INSERTs do schema.sql)
# ---------------------------------------------------------------------

DESENVOLVEDORAS = [
    ("Nintendo EPD",
     "Divisão de desenvolvimento da Nintendo, responsável por franquias como Zelda e Mario."),
    ("Team Cherry",
     "Estúdio independente australiano criador de Hollow Knight."),
    ("Maddy Makes Games",
     "Estúdio independente canadense criador de Celeste."),
    ("Supergiant Games",
     "Estúdio independente americano conhecido por Bastion, Transistor e Hades."),
    ("CD Projekt Red",
     "Estúdio polonês responsável pela série The Witcher e por Cyberpunk 2077."),
]

GENEROS = ["Ação", "Aventura", "RPG", "Plataforma", "Metroidvania", "Roguelike"]

PLATAFORMAS = [
    ("PC", None),
    ("PlayStation 4", date(2013, 11, 15)),
    ("PlayStation 5", date(2020, 11, 12)),
    ("Xbox One", date(2013, 11, 22)),
    ("Nintendo Switch", date(2017, 3, 3)),
]

JOGOS = [
    {
        "nome": "The Legend of Zelda: Breath of the Wild",
        "data": date(2017, 3, 3),
        "descricao": "Aventura de mundo aberto em que Link explora o reino de Hyrule.",
        "dev": "Nintendo EPD",
        "generos": ["Ação", "Aventura"],
        "plataformas": ["Nintendo Switch"],
    },
    {
        "nome": "Hollow Knight",
        "data": date(2017, 2, 24),
        "descricao": "Exploração e combate em um vasto reino subterrâneo de insetos.",
        "dev": "Team Cherry",
        "generos": ["Ação", "Aventura", "Metroidvania"],
        "plataformas": ["PC", "PlayStation 4", "Xbox One", "Nintendo Switch"],
    },
    {
        "nome": "Celeste",
        "data": date(2018, 1, 25),
        "descricao": "Plataforma desafiador sobre a escalada de uma montanha.",
        "dev": "Maddy Makes Games",
        "generos": ["Plataforma"],
        "plataformas": ["PC", "PlayStation 4", "Xbox One", "Nintendo Switch"],
    },
    {
        "nome": "Hades",
        "data": date(2020, 9, 17),
        "descricao": "Roguelike de ação em que o jogador tenta escapar do submundo grego.",
        "dev": "Supergiant Games",
        "generos": ["Ação", "Roguelike"],
        "plataformas": ["PC", "PlayStation 4", "PlayStation 5", "Xbox One",
                        "Nintendo Switch"],
    },
    {
        "nome": "The Witcher 3: Wild Hunt",
        "data": date(2015, 5, 19),
        "descricao": "RPG de mundo aberto estrelado pelo bruxo Geralt de Rívia.",
        "dev": "CD Projekt Red",
        "generos": ["RPG", "Aventura"],
        "plataformas": ["PC", "PlayStation 4", "Xbox One", "Nintendo Switch"],
    },
]

# Usuário de demonstração (a senha só vira hash de verdade na versão final)
USUARIO_DEMO = ("demo@exemplo.com", "jogador_demo", "123456789",
                date(2000, 5, 20))

# (plataforma, nome da conta)
CONTAS_DEMO = [
    ("PC", "jogador_demo_steam"),
    ("Nintendo Switch", "SW-0000-0000-0000"),
]

# (jogo, plataforma, status, nota, review, data_inicio, data_fim)
REGISTROS_DEMO = [
    ("The Legend of Zelda: Breath of the Wild", "Nintendo Switch", "zerei", 10,
     "Explorar Hyrule sem guia é uma experiência única.",
     date(2023, 1, 10), date(2023, 3, 2)),
    ("Hollow Knight", "PC", "jogando", None, None, date(2024, 2, 1), None),
    ("Celeste", "Nintendo Switch", "aposentei", 8,
     "Divertido, mas não pretendo voltar tão cedo.",
     date(2022, 6, 15), date(2022, 6, 30)),
    ("The Witcher 3: Wild Hunt", "PC", "quero_jogar", None, None, None, None),
]


# ---------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------

def buscar_ou_criar(session, classe, nome, *args):
    """Procura pelo nome; se não existir, cria e adiciona à sessão.

    Isso é o que permite rodar o seed várias vezes sem duplicar nada.
    """
    item = session.query(classe).filter(classe.nome == nome).first()
    if item is None:
        item = classe(nome, *args)
        session.add(item)
    return item


def popular_catalogo(session):
    """Cria desenvolvedoras, gêneros, plataformas e jogos (com suas ligações)."""
    devs = {nome: buscar_ou_criar(session, Desenvolvedora, nome, descricao)
            for nome, descricao in DESENVOLVEDORAS}
    generos = {nome: buscar_ou_criar(session, Genero, nome)
               for nome in GENEROS}
    plataformas = {nome: buscar_ou_criar(session, Plataforma, nome, data)
                   for nome, data in PLATAFORMAS}

    jogos = {}
    for dados in JOGOS:
        jogo = session.query(Jogo).filter(Jogo.nome == dados["nome"]).first()
        if jogo is None:
            jogo = Jogo(dados["nome"], dados["descricao"], dados["data"])
            # as ligações são feitas pelos relationships, sem mexer em ids
            jogo.desenvolvedora = devs[dados["dev"]]
            jogo.generos = [generos[g] for g in dados["generos"]]
            jogo.plataformas = [plataformas[p] for p in dados["plataformas"]]
            session.add(jogo)
        jogos[dados["nome"]] = jogo

    return jogos, plataformas


def popular_usuario_demo(session, jogos, plataformas):
    """Cria o usuário de demonstração com contas e registros."""
    email, username, senha, nascimento = USUARIO_DEMO
    usuario = session.query(Usuario).filter(Usuario.email == email).first()
    if usuario is not None:
        return  # já existe, nada a fazer

    usuario = Usuario(email, username, generate_password_hash(senha), nascimento)
    session.add(usuario)

    for nome_plataforma, nome_conta in CONTAS_DEMO:
        conta = PossuiConta(nome_conta)
        conta.conta = usuario
        conta.plataforma_conta = plataformas[nome_plataforma]
        session.add(conta)

    for (nome_jogo, nome_plataforma, status, nota, review,
         inicio, fim) in REGISTROS_DEMO:
        registro = Registro(status, nota, review, inicio, fim)
        registro.usuario_registrou = usuario
        registro.jogo_registrado = jogos[nome_jogo]
        registro.plataforma_registrada = plataformas[nome_plataforma]
        session.add(registro)


def conferir(session):
    """Percorre os relationships para mostrar que tudo está ligado."""
    print("\n--- Catálogo ---")
    for jogo in session.query(Jogo).order_by(Jogo.nome).all():
        print(f"{jogo.nome} | {jogo.desenvolvedora.nome} | "
              f"{[g.nome for g in jogo.generos]} | "
              f"{[p.nome for p in jogo.plataformas]}")

    print("\n--- Usuários ---")
    for usuario in session.query(Usuario).all():
        print(f"{usuario.username}")
        for conta in usuario.contas:
            print(f"  conta em {conta.plataforma_conta.nome}: {conta.nome_conta}")
        for r in usuario.registros:
            print(f"  {r.jogo_registrado.nome} ({r.plataforma_registrada.nome}): "
                  f"{r.status}, nota {r.nota}")


# ---------------------------------------------------------------------

def popular_banco():
    """Insere os dados iniciais se ainda não existirem. Seguro rodar sempre."""
    session = Session()
    try:
        jogos, plataformas = popular_catalogo(session)
        session.commit()
        popular_usuario_demo(session, jogos, plataformas)
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def main():
    """Uso manual: python seed.py (popula e mostra o resultado)."""
    popular_banco()
    session = Session()
    try:
        print("Seed concluído.")
        conferir(session)
    finally:
        session.close()


if __name__ == "__main__":
    main()
