"""Tenta violar de propósito as regras do banco para confirmar que elas agem.

Nada é gravado: cada tentativa termina em rollback.
Rode DEPOIS do seed, a partir da pasta raiz do projeto:

    python teste_restricoes.py
"""
from datetime import date

from sqlalchemy.exc import IntegrityError

from model import Session, Usuario, Jogo, Plataforma, Registro, PossuiConta

ZELDA = "The Legend of Zelda: Breath of the Wild"


def novo_registro(session, nome_jogo, nome_plataforma, status="jogando",
                  nota=None, data_inicio=None, data_fim=None):
    """Monta um registro do usuário de demonstração e o adiciona à sessão."""
    usuario = session.query(Usuario).filter(Usuario.username == "jogador_demo").first()
    jogo = session.query(Jogo).filter(Jogo.nome == nome_jogo).first()
    plataforma = session.query(Plataforma).filter(Plataforma.nome == nome_plataforma).first()

    registro = Registro(status, nota, None, data_inicio, data_fim)
    registro.usuario_registrou = usuario
    registro.jogo_registrado = jogo
    registro.plataforma_registrada = plataforma
    session.add(registro)


def tenta(descricao, acao):
    """Executa a ação; o esperado é que o banco a recuse (IntegrityError)."""
    session = Session()
    try:
        acao(session)
        session.flush()  # envia o INSERT: é aqui que o banco confere as regras
        print(f"[FALHOU] {descricao}: foi aceito, mas deveria ser recusado")
    except IntegrityError:
        print(f"[OK]     {descricao}: recusado pelo banco")
    finally:
        session.rollback()
        session.close()


TESTES = [
    ("registro duplicado (mesmo usuário, jogo e plataforma)",
     lambda s: novo_registro(s, ZELDA, "Nintendo Switch")),

    ("nota fora de 0 a 10",
     lambda s: novo_registro(s, "Hades", "PC", nota=11)),

    ("status inválido",
     lambda s: novo_registro(s, "Hades", "PC", status="inventado")),

    ("data de fim anterior à data de início",
     lambda s: novo_registro(s, "Hades", "PC",
                             data_inicio=date(2024, 5, 1),
                             data_fim=date(2024, 4, 1))),

    ("plataforma que o jogo não possui (Zelda no PC)",
     lambda s: novo_registro(s, ZELDA, "PC")),

    ("e-mail repetido com maiúsculas diferentes",
     lambda s: s.add(Usuario("DEMO@exemplo.com", "outra_pessoa", "x",
                             date(2000, 1, 1)))),
]


def testa_cascata():
    """Apagar o usuário deve apagar seus registros e contas."""
    session = Session()
    try:
        usuario = session.query(Usuario).filter(Usuario.username == "jogador_demo").first()
        session.delete(usuario)
        session.flush()
        registros = session.query(Registro).count()
        contas = session.query(PossuiConta).count()
        resultado = "OK    " if registros == 0 and contas == 0 else "FALHOU"
        print(f"[{resultado}] apagar usuário: sobraram {registros} registros "
              f"e {contas} contas (esperado: 0 e 0)")
    finally:
        session.rollback()
        session.close()


if __name__ == "__main__":
    for descricao, acao in TESTES:
        tenta(descricao, acao)
    testa_cascata()
