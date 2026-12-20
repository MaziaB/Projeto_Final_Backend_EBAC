-Variáveis de Ambiente:
URL = os.getenv("URL")
MEU_USUARIO = os.getenv("MEU_USUARIO")
MINHA_SENHA = os.getenv("MINHA_SENHA")
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
CACHE_TTL_SECONDS = 300

-Inicialização do Fastapi:
app = FastAPI(
    title="API de comunicação com Pokeapi",
    description="API para compartilhamento de dados com a Pokeapi",
    version="0.1.0",
)

-Inicialização do método HTTPBasic:
security = HTTPBasic()

-Criação e configuração do BD:
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

-Variável de ambiente:
REDIS_URL = os.getenv("REDIS_URL") !!!!!!!!!!!!!!!!!!!!!!!!!

-Cliente redis:
redis_client = redis.from_url(REDIS_URL, decode_responses=True) !!!!!!!!!!!!!!!!!!

2.redis_client = redis.Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        db=0,
        decode_responses=True,
    )

-Recebe os dados do BD
db = SessionLocal()

usuario_correto = secrets.compare_digest(
        credentials.username.encode("utf-8"),
        MEU_USUARIO.encode("utf-8"),
    )

senha_correta = secrets.compare_digest(
        credentials.password.encode("utf-8"),
        MINHA_SENHA.encode("utf-8"),
    )

-Parâmetro que recebe a classe HTTPBasicCredentials:
credentials: HTTPBasicCredentials = Depends(security)

raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos!",
            headers={"WWW-Authenticate": "Basic"},
        )

chaves = redis_client.keys("pokemon:*")
pokemons = []

