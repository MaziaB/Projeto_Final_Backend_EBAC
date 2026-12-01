Projeto Final Backend EBAC - API de comunicação com a PokeAPI 

API para comunicação com PokeAPI: FastAPI para a configuração da API; Pydantic para validaão e formatação dos dados das requisições; SQLAlchemy e SQLite para armazenamento local de cache. O endpoint get (/pokemons) primeiro procura no cache, com SQLalchemy, as informações dos pokemons, caso não tenha dados no cache, a API faz a requisição na PokeAPI. A mesma ordem de busca vale para o endpoint get (/pokemons/{pokemon_id}), a diferença é que esse endpoint busca por ID. A API faz um armazenamento local de cache para otimzar o desempenho da aplicação.

Linguagem e Tecnologias:
Python | FastAPI | Pydantic | SQLalchemy | SQLite | Redis | Docker | Pytest | Render | GitHub Actions

Como rodar localmente:

A aplicação sobe com docker-compose, comandos: podman machine init (para criar o ambiente virtual);
podman machine start (para inicializar o ambiente virtual); podman-compose build (para construir a imagem docker); podman-compose up -d (para subir o container).

Como executar os testes:
Comando no terminal - pytest (para iniciar a sessão de teste)
Comando no terminal - poetry run pytest --cov=. (para gerar o relatório de cobertura dos testes)

Link da API em produção:

Exemplo de requisição e resposta da API: