import os
import time
import random
import queue
import threading
import requests
from typing import List, Dict, Callable

from ml.mock_data import ensure_mock_assets

# Fila thread-safe global para enviar os logs das passagens em tempo real para a CLI ler e renderizar
log_queue = queue.Queue()

# Lista de placas adicionais fictícias (algumas batem com os veículos cadastrados no DB, outras geram "placa fria")
PLACAS_MOCK = [
    # Cadastrados no seed original
    "ABC1D23", "XYZ9K87", "MNO4B56", "KJG5F32", "QWE0Z12",
    "PLM3Y45", "VTR7X89", "JHG8W76", "NXZ2M34", "KLO9H56",
    # Placas não cadastradas (gera alerta de veículo não identificado)
    "KPT9J88", "DFG4T12", "LUI8Y22", "AAA0A00", "BR99ZZZ"
]

def enviar_passagem(
    server_url: str,
    camera_codigo: str,
    velocidade: int,
    sinal_vermelho: bool,
    placa: str,
    image_path: str
) -> dict:
    """
    Envia uma única requisição HTTP POST Multipart contendo a imagem
    e os metadados da passagem da câmera para a API.
    Mede também o tempo total de resposta sob o ponto de vista do cliente (RTT).
    """
    url = f"{server_url}/passagem"
    
    # Prepara os metadados do formulário HTTP
    payload = {
        "camera_codigo": camera_codigo,
        "velocidade_aferida": str(velocidade),
        "sinal_vermelho_ativo": "true" if sinal_vermelho else "false",
        "placa_sugerida": placa
    }

    start_rtt = time.time()
    try:
        # Abre a imagem de teste em modo binário
        with open(image_path, "rb") as img_file:
            files = {
                "file": (os.path.basename(image_path), img_file, "image/jpeg")
            }
            
            # Executa a requisição HTTP
            response = requests.post(url, data=payload, files=files, timeout=10)
            
            rtt_ms = int((time.time() - start_rtt) * 1000)
            
            if response.status_code == 200:
                res_data = response.json()
                res_data["rtt_cliente_ms"] = rtt_ms
                res_data["sucesso"] = True
                return res_data
            else:
                return {
                    "sucesso": False,
                    "erro": f"Status HTTP {response.status_code}: {response.text}",
                    "rtt_cliente_ms": rtt_ms
                }
    except Exception as e:
        rtt_ms = int((time.time() - start_rtt) * 1000)
        return {
            "sucesso": False,
            "erro": f"Erro de conexão: {str(e)}",
            "rtt_cliente_ms": rtt_ms
        }

def worker_camera(
    server_urls: List[str],
    camera: dict,
    total_requisicoes: int,
    delay_entre_requisicoes: float,
    imagens: List[str],
    stop_event: threading.Event
):
    """
    Trabalhador concorrente (Thread) que simula o fluxo de tráfego de uma única câmera urbana.
    Envia rajadas de passagens com comportamentos realistas na via.
    Alterna os envios entre as réplicas da API configuradas (Client-Side Load Balancing).
    """
    camera_codigo = camera["codigo"]
    limite = camera["limite_velocidade"]

    for i in range(total_requisicoes):
        if stop_event.is_set():
            break

        # 1. Simula comportamento do trânsito na via
        # 70% Verde, 10% Amarelo, 20% Vermelho
        rand_sinal = random.random()
        sinal_vermelho = rand_sinal < 0.20
        
        # Velocidade: a maioria anda no limite, alguns correm (infrações)
        rand_vel = random.random()
        if rand_vel < 0.70:
            # Motorista dentro da velocidade da via (30km/h até o limite)
            velocidade = random.randint(max(20, limite - 25), limite)
        elif rand_vel < 0.90:
            # Excesso de velocidade leve a moderado (limite até 35% acima)
            velocidade = random.randint(limite + 1, int(limite * 1.35))
        else:
            # Infrator grave (acima de 35% do limite, chegando a mais de 100km/h)
            velocidade = random.randint(int(limite * 1.36), max(110, int(limite * 1.6)))

        # Se o semáforo estiver vermelho, a maioria para (velocidade = 0)
        # Mas 15% avança o sinal vermelho correndo!
        if sinal_vermelho:
            if random.random() > 0.15:
                velocidade = 0
            else:
                velocidade = random.randint(30, limite + 20)

        # 2. Escolhe veículo e imagem aleatória
        placa = random.choice(PLACAS_MOCK)
        imagem_selecionada = random.choice(imagens)

        # Seleciona qual nó de API irá processar esta passagem usando Round-Robin no cliente
        url_selecionada = server_urls[i % len(server_urls)]

        # 3. Dispara a requisição para o servidor
        resultado = enviar_passagem(
            server_url=url_selecionada,
            camera_codigo=camera_codigo,
            velocidade=velocidade,
            sinal_vermelho=sinal_vermelho,
            placa=placa,
            image_path=imagem_selecionada
        )

        # Envia o resultado para a fila que a CLI consome
        log_queue.put({
            "camera_codigo": camera_codigo,
            "resultado": resultado,
            "timestamp": time.time()
        })

        # Aguarda o intervalo de tempo configurado antes do próximo veículo passar
        time.sleep(delay_entre_requisicoes + random.uniform(-0.1, 0.3))

def iniciar_simulacao_concorrente(
    server_url: str,
    cameras: List[dict],
    passagens_por_camera: int,
    delay: float,
    stop_event: threading.Event
) -> List[threading.Thread]:
    """
    Inicializa múltiplas threads paralelas (uma para cada câmera urbana simulada)
    para disparar rajadas concorrentes contra os servidores FastAPI.
    Suporta múltiplas URLs locais separadas por vírgulas para balanceamento client-side.
    """
    # Garante que as imagens de mock estejam prontas na máquina local
    imagens = ensure_mock_assets()

    # Divide a string de URLs caso o usuário passe múltiplos servidores locais (ex: "http://localhost:8001,http://localhost:8002")
    urls = [u.strip() for u in server_url.split(",")] if "," in server_url else [server_url]
    
    threads = []
    for cam in cameras:
        t = threading.Thread(
            target=worker_camera,
            args=(urls, cam, passagens_por_camera, delay, imagens, stop_event),
            daemon=True
        )
        t.start()
        threads.append(t)
        
    return threads
