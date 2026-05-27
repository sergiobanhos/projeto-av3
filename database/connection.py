import os
import time
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Resolve a pasta raiz do projeto para criar o banco SQLite absoluto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "transito.db")

DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    f"sqlite:///{DB_PATH}"
)

# Configurações de conexões concorrentes específicas para cada SGBD
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    # Configurações do SQLite para lidar de forma mais robusta com concorrência:
    # WAL (Write-Ahead Logging) ajuda a evitar "database is locked" permitindo leituras concorrentes com escrita.
    # busy_timeout define o tempo que o SQLite aguarda uma trava ser liberada antes de falhar.
    connect_args = {"check_same_thread": False, "timeout": 30}

# Cria o engine do SQLAlchemy
# Para PostgreSQL, adicionamos pool_pre_ping para reconectar em caso de queda de conexão
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True if not DATABASE_URL.startswith("sqlite") else False
)

# Criamos a Session local
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para herança dos modelos SQLAlchemy
Base = declarative_base()

def get_db():
    """
    Dependency do FastAPI para obter a sessão do banco de dados.
    Garante que a conexão seja aberta por requisição e fechada ao final de forma limpa.
    Simula latência de comunicação com o banco de dados se FORCE_SIMULATION estiver ativo.
    """
    from server.config import FORCE_SIMULATION
    import random

    # Simula latência de rede/conexão de rede para abrir conexão com o DB (15ms a 35ms)
    if FORCE_SIMULATION:
        time.sleep(random.uniform(0.015, 0.035))

    db = SessionLocal()
    try:
        yield db
    finally:
        # Simula latência de rede/conexão para salvar/commitar e fechar a conexão (10ms a 25ms)
        if FORCE_SIMULATION:
            time.sleep(random.uniform(0.010, 0.025))
        db.close()

def init_db_with_retry(max_retries=5, delay=2):
    """
    Inicializa o banco de dados com retentativas.
    Essencial em sistemas distribuídos (Docker Compose), pois a API pode inicializar
    antes do container do PostgreSQL estar pronto para aceitar conexões.
    """
    print(f"[*] Tentando conectar ao banco de dados: {DATABASE_URL}")
    for i in range(max_retries):
        try:
            # Testa conexão
            with engine.connect() as connection:
                print("[+] Conexão com o banco de dados estabelecida com sucesso!")
                
                # Ativa o modo WAL no SQLite para melhor concorrência de escrita/leitura
                if DATABASE_URL.startswith("sqlite"):
                    from sqlalchemy import text
                    connection.execute(text("PRAGMA journal_mode=WAL;"))
                    connection.execute(text("PRAGMA synchronous=NORMAL;"))
                    print("[+] Modo WAL e synchronous=NORMAL ativados no SQLite.")
                return True
        except Exception as e:
            print(f"[!] Erro ao conectar ao banco de dados (Tentativa {i+1}/{max_retries}): {e}")
            if i < max_retries - 1:
                time.sleep(delay)
    print("[-] Não foi possível estabelecer conexão com o banco de dados. Encerrando.")
    return False
