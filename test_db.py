import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import Base, PokemonDB, app, sessao_db

DATABASE_URL_TEST = "sqlite:///:memory:"
engine = create_engine(
    DATABASE_URL_TEST,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_sessao_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[sessao_db] = override_sessao_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def mock_redis(mocker):
    mock_redis_client = mocker.patch("app.redis_client", autospec=True)
    mock_redis_client.get.return_value = None
    return mock_redis_client


@pytest.fixture(autouse=True)
def mock_httpx(mocker):
    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "count": 20,
        "next": None,
        "previous": None,
        "results": [
            {"name": f"pokemon-{i}", "url": f"https://pokeapi.co/api/v2/pokemon/{i}/"}
            for i in range(1, 21)
        ],
    }

    mock_client_instance = AsyncMock()
    mock_client_instance.get.return_value = mock_response
    mock_client_instance.__aenter__.return_value = mock_client_instance
    mock_client_instance.__aexit__.return_value = None

    mocker.patch("app.httpx.AsyncClient", return_value=mock_client_instance)


@pytest.fixture(scope="function")
def db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_get_pokemons():
    response = client.get("/pokemons", auth=("admin", "admin"))
    assert response.status_code == 200

    data = response.json()
    assert data["page"] == 1
    assert len(data["pokemons"]) == 20
    assert data["pokemons"][0]["name"] == "pokemon-1"


def test_get_pokemon_por_id(db):
    pikachu = PokemonDB(
        pokemon_id=25,
        nome_pokemon="Pikachu",
        altura_pokemon=70.0,
        peso_pokemon=30.0,
        tipo_pokemon="Elétrico",
    )
    db.add(pikachu)
    db.commit()

    response = client.get("/pokemons/25", auth=("admin", "admin"))
    assert response.status_code == 200

    data = response.json()
    assert data["nome_pokemon"] == "Pikachu"
    assert data["altura_pokemon"] == 70.0
    assert data["peso_pokemon"] == 30.0
    assert data["tipo_pokemon"] == "Elétrico"