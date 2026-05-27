import os
from dotenv import load_dotenv

# Carrega arquivos .env se existirem
load_dotenv()

# Identificador exclusivo da réplica/nó da API. 
# Em ambientes distribuídos com Docker Compose, cada réplica receberá um nome (ex: "api-replica-1").
INSTANCE_NAME = os.getenv("INSTANCE_NAME", "api-local-developer")

# Porta padrão de execução
PORT = int(os.getenv("PORT", "8000"))

# Força o motor de visão computacional a rodar em modo simulado
# Útil para economizar 100% de CPU em computadores mais limitados ao simular carga distribuída
FORCE_SIMULATION = os.getenv("FORCE_SIMULATION", "False").lower() in ("true", "1", "yes")

# URL do banco de dados
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./transito.db")
