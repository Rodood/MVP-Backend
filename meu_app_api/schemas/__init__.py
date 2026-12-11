from schemas.genero import GeneroSchema
from schemas.plataforma import PlataformaSchema
from schemas.jogo import JogoViewSchema, JogoViewSchemaDetailed, JogoBuscaSchema, \
                         ListagemJogosSchema, JogoId, apresenta_jogo, \
                         apresenta_jogos
from schemas.usuario import UsuarioSchema, UsuarioCadastroSchema, UsuarioLoginSchema, \
                            UsuarioDelSchema, UsuarioId, UsuarioModificacaoSchema, \
                            UsuarioIdentificacao, apresenta_usuario, validar_usuario
from schemas.error import ErrorSchema
