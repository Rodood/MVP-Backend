# Katalog - Back-End
---
## Descrição

Este projeto de MVP é uma API criada com python, Flask, SQLAlchemy e SQLite que busca juntar as funções de criação de wishlists, review e biblioteca de jogos em um só lugar.

Minha principal intenção com ele é também facilitar a vida dos usuários ao permitir encontrar jogos de acordo com o gênero ou plataforma que estão disponíveis, registrar jogos que já jogou e suas opiniões neles com uso de notas e criar lista de desejos ou que pretende jogar no futuro.

O front do projeto se encontra no repositório: [https://github.com/Rodood/MVP-Front](https://github.com/Rodood/MVP-Front) e ele espera a API na rota `http://127.0.0.1:5000/`

---
## Como executar

Será necessário ter todas as libs pyhton listadas no `requirements.txt` instaladas.
Após clonar o repositório, é necessário ir ao diretório raiz, pelo terminal, para poder executar os comandos abaixo.

Utilize o ambiente virtual que desejar para executar o projeto, mas é fortemente indicado o uso de um.

```
pip install -r requirements.txt 
```

Este comando instala as dependências/bibliotecas, descritas no arquivo `requirements.txt`.

```
python seed.py         
```

Este comando cria e popula a database já com alguns jogos, gêneros e plataformas já que não é possível adicionar esses itens manualmente.
Ele também cria e coloca um usuário que já possui registros no banco para poder ser usado como teste. O email e senha do usuário são "demo@exemplo.com" e "123456789" respectivamente.

Todas essas informações e mais estão descritas no arquivo `seed.py` caso deseje ler antes.

Para executar a API, utilize o comando:

```
flask run --host 0.0.0.0 --port 5000   
```

Abra o [http://localhost:5000/](http://localhost:5000/) no navegador para verificar o status da API.

O Swagger fica em `/openapi` e por lá é possível testar as rotas.

---
## Tecnologias

As tecnologias usadas para o projeto são:
- Python 3.11
- Flask
- flask-openapi3
- SQLAlchemy
- SQLite