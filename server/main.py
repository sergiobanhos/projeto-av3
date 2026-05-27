import sys
import os
# Garante que o diretório raiz do projeto esteja no path para evitar erros de importação local
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from server.config import INSTANCE_NAME, PORT
from server.routes import router
from database.connection import init_db_with_retry
from database.seed import seed_db
from ml.mock_data import ensure_mock_assets

# Inicialização da aplicação FastAPI
app = FastAPI(
    title=f"API de Fiscalização de Trânsito Distribuída - {INSTANCE_NAME}",
    description="Interface de alta escalabilidade para inferência de Visão Computacional e regras de tráfego urbano.",
    version="1.0.0"
)

# Configuração de CORS para permitir conexões de painéis web no frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclui os endpoints principais de passagens, multas e estatísticas
app.include_router(router)

@app.on_event("startup")
def startup_event():
    """
    Rotinas executadas ao iniciar cada nó/réplica da API.
    Essencial em sistemas distribuídos para garantir sincronismo de inicialização do banco.
    """
    print(f"\n========================================================")
    print(f"[*] Iniciando instância da API: {INSTANCE_NAME}")
    print(f"========================================================")
    
    # 1. Tenta estabelecer conexão com o banco (Postgres ou SQLite local)
    db_ready = init_db_with_retry(max_retries=5, delay=2)
    
    if db_ready:
        # 2. Executa a migração das tabelas e o seed de dados se necessário
        try:
            seed_db()
        except Exception as e:
            print(f"[!] Erro ao rodar seed inicial do banco: {e}")
    else:
        print("[!] ATENÇÃO: Falha crítica na conexão com o Banco de Dados!")

    # 3. Garante que as imagens de teste/assets existam no diretório compartilhado
    try:
        ensure_mock_assets()
    except Exception as e:
        print(f"[!] Erro ao inicializar assets sintéticos: {e}")

    print(f"\n[+] Instância {INSTANCE_NAME} pronta para processar requisições!\n")

@app.get("/", response_class=HTMLResponse)
def root():
    """Retorna uma página de boas-vindas estilizada com os dados do nó da API."""
    return f"""
    <html>
        <head>
            <title>Trânsito Distribuído - {INSTANCE_NAME}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
                    color: white;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                }}
                .card {{
                    background: rgba(255, 255, 255, 0.1);
                    backdrop-filter: blur(10px);
                    border-radius: 15px;
                    padding: 40px;
                    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
                    border: 1px solid rgba(255, 255, 255, 0.18);
                    text-align: center;
                    max-width: 500px;
                }}
                h1 {{ margin-top: 0; color: #00f2fe; }}
                .badge {{
                    background-color: #4caf50;
                    color: white;
                    padding: 8px 16px;
                    border-radius: 20px;
                    font-weight: bold;
                    display: inline-block;
                    margin-bottom: 20px;
                }}
                p {{ line-height: 1.6; color: #e0e0e0; }}
                .details {{
                    background: rgba(0, 0, 0, 0.2);
                    padding: 15px;
                    border-radius: 8px;
                    font-family: monospace;
                    text-align: left;
                    margin-top: 20px;
                }}
            </style>
        </head>
        <body>
            <div class="card">
                <div class="badge">NÓ ATIVO</div>
                <h1>Trânsito Distribuído</h1>
                <p>Nó de processamento da API de Fiscalização e Visão Computacional em execução no ambiente distribuído.</p>
                <div class="details">
                    <strong>Nome da Instância:</strong> {INSTANCE_NAME}<br>
                    <strong>Status:</strong> Operando normalmente<br>
                    <strong>Endpoints Úteis:</strong><br>
                    - <a href="/docs" style="color: #00f2fe;">/docs</a> (Documentação OpenAPI Swagger)<br>
                    - <a href="/health" style="color: #00f2fe;">/health</a> (Métricas de Saúde)<br>
                    - <a href="/estatisticas" style="color: #00f2fe;">/estatisticas</a> (Monitoramento Distribuição)
                </div>
            </div>
        </body>
    </html>
    """

if __name__ == "__main__":
    # Permite rodar de forma direta e local pelo comando `python server/main.py`
    uvicorn.run("server.main:app", host="0.0.0.0", port=PORT, reload=True)
