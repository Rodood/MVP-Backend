from schemas.genero import GeneroSchema, GeneroBuscaSchema, ListagemGenerosSchema, \
                            apresenta_generos
from schemas.plataforma import PlataformaSchema, PlataformaBuscaSchema, ListagemPlataformasSchema, \
                                apresenta_plataformas
from schemas.jogo import JogoViewSchema, JogoViewSchemaDetailed, JogoBuscaSchema, \
                         ListagemJogosSchema, JogoId, apresenta_jogo, \
                         apresenta_jogos
from schemas.usuario import UsuarioSchema, UsuarioCadastroSchema, UsuarioLoginSchema, \
                            UsuarioDelSchema, UsuarioId, UsuarioModificacaoSchema, \
                            UsuarioIdentificacao, apresenta_usuario, validar_usuario
from schemas.registro import RegistroViewSchema, RegistroBuscaSchema, RegistroCriaSchema, \
                            RegistroDelSchema, RegistroId, RegistroModificaSchema, \
                            ListagemRegistrosSchema, validar_registro, apresenta_registro, \
                            apresenta_registros
from schemas.error import ErrorSchema
