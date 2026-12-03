Projeto Final Backend EBAC - API de comunicação com a PokeAPI 

Linguagem e Tecnologias:
Python | FastAPI | Pydantic | SQLalchemy | SQLite | Redis | Docker | Pytest | Render | GitHub Actions

API Python: FastAPI para a configuração da API; Pydantic para validação e formatação dos dados das requisições; SQLAlchemy e SQLite para armazenamento local de cache e interação entre banco de dados e API. O endpoint get (/pokemons) primeiro procura no cache, com SQLalchemy, as informações dos pokemons, caso não tenha dados no cache, a API faz a requisição na PokeAPI (API externa). A mesma ordem de busca vale para o endpoint get (/pokemons/{pokemon_id}), a diferença é que esse endpoint busca por ID. A API faz um armazenamento local de cache para otimzar o desempenho da aplicação. A aplicação passa por uma pipeline de CI/CD no GitHub Actions, através de um arquivo de configuração 'workflow', para validação do código e testes; o deploy é feito no Render. 

Como rodar localmente:
A aplicação sobe com docker-compose, comandos: podman machine init (para criar o ambiente virtual);
podman machine start (para inicializar o ambiente virtual); podman-compose build (para construir a imagem docker); podman-compose up -d (para subir o container).

Testes:
Foram elaborados testes, com Pytest, para validar o funcionamento dos endpoints, autenticação de usuário e comunicação com banco de dados (cache). Os testes utilizam mocks para simular requisições e respostas da PokeAPI e fixtures para reutilização dessas configurações nas funções de teste.
Como executar os testes:
Comando no terminal - pytest (para iniciar a sessão de teste)
Comando no terminal - poetry run pytest --cov=. (para gerar o relatório de cobertura dos testes)

Link da API em produção:
https://projeto-final-backend-ebac.onrender.com

Exemplo de requisição e resposta da API:
Endpoint - get /pokemons

curl -X 'GET' \
  'https://projeto-final-backend-ebac.onrender.com/pokemons?page=1&limit=20' \
  -H 'accept: */*'

URL da requisição: https://projeto-final-backend-ebac.onrender.com/pokemons?page=1&limit=20

Resposta:
{
  "page": 1,
  "limit": 20,
  "offset": 0,
  "total": 1351,
  "next": "/pokemons?page=2&limit=20",
  "previous": null,
  "pokemons": [
    {
      "name": "bulbasaur",
      "url": "https://pokeapi.co/api/v2/pokemon/1/"
    },
    {
      "name": "ivysaur",
      "url": "https://pokeapi.co/api/v2/pokemon/2/"
    },
    {
      "name": "venusaur",
      "url": "https://pokeapi.co/api/v2/pokemon/3/"
    },
    {
      "name": "charmander",
      "url": "https://pokeapi.co/api/v2/pokemon/4/"
    },
    {
      "name": "charmeleon",
      "url": "https://pokeapi.co/api/v2/pokemon/5/"
    },
    {
      "name": "charizard",
      "url": "https://pokeapi.co/api/v2/pokemon/6/"
    },
    {
      "name": "squirtle",
      "url": "https://pokeapi.co/api/v2/pokemon/7/"
    },
    {
      "name": "wartortle",
      "url": "https://pokeapi.co/api/v2/pokemon/8/"
    },
    {
      "name": "blastoise",
      "url": "https://pokeapi.co/api/v2/pokemon/9/"
    },
    {
      "name": "caterpie",
      "url": "https://pokeapi.co/api/v2/pokemon/10/"
    },
    {
      "name": "metapod",
      "url": "https://pokeapi.co/api/v2/pokemon/11/"
    },
    {
      "name": "butterfree",
      "url": "https://pokeapi.co/api/v2/pokemon/12/"
    },
    {
      "name": "weedle",
      "url": "https://pokeapi.co/api/v2/pokemon/13/"
    },
    {
      "name": "kakuna",
      "url": "https://pokeapi.co/api/v2/pokemon/14/"
    },
    {
      "name": "beedrill",
      "url": "https://pokeapi.co/api/v2/pokemon/15/"
    },
    {
      "name": "pidgey",
      "url": "https://pokeapi.co/api/v2/pokemon/16/"
    },
    {
      "name": "pidgeotto",
      "url": "https://pokeapi.co/api/v2/pokemon/17/"
    },
    {
      "name": "pidgeot",
      "url": "https://pokeapi.co/api/v2/pokemon/18/"
    },
    {
      "name": "rattata",
      "url": "https://pokeapi.co/api/v2/pokemon/19/"
    },
    {
      "name": "raticate",
      "url": "https://pokeapi.co/api/v2/pokemon/20/"
    }
  ]
}