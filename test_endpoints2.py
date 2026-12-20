import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ.setdefault("URL", "https://pokeapi.co/api/v2/pokemon/")
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_pokemon.db")
os.environ.setdefault("MEU_USUARIO", "admin")
os.environ.setdefault("MINHA_SENHA", "admin")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379")

import app as app_module  # noqa: E402

TEST_DB_PATH = "./test_pokemon.db"
engine = create_engine(
    f"sqlite:///{TEST_DB_PATH}", connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

AUTH = ("admin", "admin")


class FakeRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def setex(self, key, ttl, value):
        self.data[key] = value

    def delete(self, key):
        self.data.pop(key, None)

    def keys(self, pattern):
        prefix = pattern.replace("*", "")
        return [k for k in self.data if k.startswith(prefix)]

    def ttl(self, key):
        return 300 if key in self.data else -2


class FakeResponse:

    def __init__(self, json_data):
        self._json_data = json_data

    def json(self):
        return self._json_data

    def raise_for_status(self):
        pass


@pytest.fixture
def fake_redis():
    return FakeRedis()


@pytest.fixture
def client(fake_redis, monkeypatch):
    app_module.Base.metadata.drop_all(bind=engine)
    app_module.Base.metadata.create_all(bind=engine)

    def override_sessao_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app_module.app.dependency_overrides[app_module.sessao_db] = override_sessao_db
    monkeypatch.setattr(app_module, "redis_client", fake_redis)

    with TestClient(app_module.app) as test_client:
        yield test_client

    app_module.app.dependency_overrides.clear()
    app_module.Base.metadata.drop_all(bind=engine)


@pytest.fixture
def pokemon_payload():
    return {
        "pokemon_id": 25,
        "nome_pokemon": "pikachu",
        "altura_pokemon": 0.4,
        "peso_pokemon": 6.0,
        "tipo_pokemon": "electric",
    }


def test_hello_world(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "World"}


def test_acesso_sem_autenticacao_retorna_401(client):
    response = client.get("/pokemons")
    assert response.status_code == 401


def test_credenciais_invalidas_retorna_401(client):
    response = client.get("/debug/redis", auth=("admin", "senha_errada"))
    assert response.status_code == 401
    assert response.json()["detail"] == "Usuário ou senha incorretos!"


def test_crud_completo_pokemon(client, fake_redis, pokemon_payload):
    response_post = client.post("/criar-pokemon", json=pokemon_payload, auth=AUTH)
    assert response_post.status_code == 201
    assert response_post.json() == pokemon_payload
    assert fake_redis.get("pokemon:25") is not None

    response_dup = client.post("/criar-pokemon", json=pokemon_payload, auth=AUTH)
    assert response_dup.status_code == 400

    response_get = client.get("/pokemons/25", auth=AUTH)
    assert response_get.status_code == 200
    assert response_get.json() == pokemon_payload

    response_debug = client.get("/debug/redis", auth=AUTH)
    assert response_debug.status_code == 200
    assert len(response_debug.json()) == 1
    assert response_debug.json()[0]["chave"] == "pokemon:25"

    atualizacao = {
        "nome_pokemon": "raichu",
        "altura_pokemon": 0.8,
        "peso_pokemon": 30.0,
        "tipo_pokemon": "electric",
    }
    response_put = client.put("/atualizar-pokemons/25", json=atualizacao, auth=AUTH)
    assert response_put.status_code == 200
    assert response_put.json()["nome_pokemon"] == "raichu"

    response_del = client.delete("/deletar-pokemon/25", auth=AUTH)
    assert response_del.status_code == 200
    assert fake_redis.get("pokemon:25") is None

    response_del_404 = client.delete("/deletar-pokemon/25", auth=AUTH)
    assert response_del_404.status_code == 404


def test_get_pokemon_inexistente_retorna_404(client):
    response = client.get("/pokemons/9999", auth=AUTH)
    assert response.status_code == 404
    assert response.json()["detail"] == "Id não cadastrado!"


def test_atualizar_pokemon_inexistente_retorna_404(client):
    response = client.put(
        "/atualizar-pokemons/9999",
        json={
            "nome_pokemon": "mew",
            "altura_pokemon": 0.4,
            "peso_pokemon": 4.0,
            "tipo_pokemon": "psychic",
        },
        auth=AUTH,
    )
    assert response.status_code == 404


@pytest.mark.parametrize("page,limit", [(0, 10), (1, 0), (-1, 5)])
def test_get_pokemons_paginacao_invalida(client, page, limit):
    response = client.get(f"/pokemons?page={page}&limit={limit}", auth=AUTH)
    assert response.status_code == 400


def test_get_pokemons_com_fake_pokeapi(client, monkeypatch):
    async def fake_get(self, url, *args, **kwargs):
        return FakeResponse(
            {
                "count": 1302,
                "next": "https://pokeapi.co/api/v2/pokemon/?offset=2&limit=2",
                "results": [
                    {"name": "bulbasaur", "url": "https://pokeapi.co/api/v2/pokemon/1/"},
                    {"name": "ivysaur", "url": "https://pokeapi.co/api/v2/pokemon/2/"},
                ],
            }
        )

    monkeypatch.setattr(app_module.httpx.AsyncClient, "get", fake_get)

    response = client.get("/pokemons?page=1&limit=2", auth=AUTH)

    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["limit"] == 2
    assert len(data["pokemons"]) == 2
    assert data["next"] == "/pokemons?page=2&limit=2"
