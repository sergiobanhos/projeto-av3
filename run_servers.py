import os
import sys
import time
import subprocess
import signal

# Adiciona a raiz ao PYTHONPATH
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

# Configurações dos servidores locais
SERVIDORES = [
    {"name": "api-local-1", "port": 8001},
    {"name": "api-local-2", "port": 8002},
    {"name": "api-local-3", "port": 8003},
]

processos = []

def encerrar_servidores(sig, frame):
    """Encerra todos os subprocessos ativos de forma limpa ao apertar Ctrl+C."""
    print("\n\n[*] Parando todos os servidores do cluster local...")
    for p, name in processos:
        try:
            print(f"[-] Parando {name} (PID: {p.pid})...")
            p.terminate()
            p.wait(timeout=3)
        except Exception:
            p.kill()
    print("[+] Todos os servidores locais foram encerrados.")
    sys.exit(0)

# Vincula o sinal de Ctrl+C (SIGINT) à função de encerramento
signal.signal(signal.SIGINT, encerrar_servidores)

def iniciar_cluster_local():
    print("====================================================================")
    print("🚦 SMART CITY - INICIALIZADOR AUTOMÁTICO DE CLUSTER LOCAL 🚦")
    print("====================================================================")
    print("[*] Iniciando 3 instâncias de API concorrentes localmente...")

    # Executável do python no ambiente virtual ativo, se houver.
    # Caso contrário, usa o python global do sistema.
    python_executable = sys.executable

    for s in SERVIDORES:
        name = s["name"]
        port = s["port"]
        
        # Define as variáveis de ambiente locais para cada processo do FastAPI
        env = os.environ.copy()
        env["INSTANCE_NAME"] = name
        env["PORT"] = str(port)
        env["FORCE_SIMULATION"] = "True"
        
        print(f"[+] Iniciando {name} na porta local: {port}...")
        
        # Executa a API localmente via subprocesso uvicorn apontando para o módulo
        p = subprocess.Popen(
            [python_executable, "-m", "server.main"],
            env=env,
            stdout=subprocess.DEVNULL, # Redireciona stdout e stderr para não poluir o terminal
            stderr=subprocess.DEVNULL
        )
        processos.append((p, name))
        time.sleep(0.5)

    print("====================================================================")
    print("[+] CLUSTER OPERANDO NORMALMENTE!")
    print(f"    - api-local-1 -> http://localhost:8001")
    print(f"    - api-local-2 -> http://localhost:8002")
    print(f"    - api-local-3 -> http://localhost:8003")
    print("====================================================================")
    print("[bold yellow]Pressione [Ctrl + C] neste terminal para encerrar todas as APIs.[/bold yellow]\n")

    # Mantém o script rodando
    while True:
        time.sleep(1)

if __name__ == "__main__":
    iniciar_cluster_local()
