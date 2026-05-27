from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from database.connection import get_db
from database.models import Camera, Veiculo, RegistroPassagem, Multa
from ml.predictor import TrafficPredictor
from server.config import INSTANCE_NAME, FORCE_SIMULATION

router = APIRouter()

# Inicializa o motor de predição/IA como um Singleton global neste módulo da réplica
predictor = TrafficPredictor(force_simulation=FORCE_SIMULATION)

@router.get("/health")
def health_check():
    """
    Retorna o status do nó do servidor e o nome da instância atual.
    Utilizado pelo Nginx para Health Check e para validação do balanceamento.
    """
    return {
        "status": "healthy",
        "instance": INSTANCE_NAME,
        "mode": "Simulado (CPU-Friendly)" if predictor.simulado else "YOLOv8 Real"
    }

@router.post("/passagem")
async def registrar_passagem(
    camera_codigo: str = Form(...),
    velocidade_aferida: int = Form(...),
    sinal_vermelho_ativo: bool = Form(...),
    placa_sugerida: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Endpoint principal. Recebe a imagem da câmera, identifica os veículos, 
    extrai a placa, valida contra as leis de trânsito e aplica multas se necessário.
    Retorna os detalhes computacionais e as multas aplicadas.
    """
    # 1. Busca a câmera correspondente
    camera = db.query(Camera).filter(Camera.codigo == camera_codigo).first()
    if not camera:
        raise HTTPException(status_code=404, detail=f"Câmera '{camera_codigo}' não encontrada no sistema.")

    try:
        # Lê os bytes da imagem enviada
        image_bytes = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao ler imagem enviada: {str(e)}")

    # 2. Executa a inferência de IA e regras de trânsito
    res = predictor.process_passagem(
        image_bytes=image_bytes,
        limite_velocidade=camera.limite_velocidade,
        velocidade_aferida=velocidade_aferida,
        sinal_vermelho_ativo=sinal_vermelho_ativo,
        placa_sugerida=placa_sugerida
    )

    placa = res["placa"]
    detections = res["detections"]
    multas_geradas = res["multas"]
    tempo_ia_ms = res["tempo_processamento_ms"]

    # 3. Cria o registro de passagem no Banco Compartilhado
    passagem = RegistroPassagem(
        camera_id=camera.id,
        placa=placa,
        velocidade_aferida=velocidade_aferida,
        sinal_vermelho_ativo=sinal_vermelho_ativo,
        instancia_processamento=INSTANCE_NAME,
        tempo_processamento_ms=tempo_ia_ms
    )
    db.add(passagem)
    db.flush() # Gera o ID da passagem sem commitar definitivamente ainda

    # 4. Registra as multas se houver infrações identificadas
    multas_salvas = []
    for m in multas_geradas:
        multa = Multa(
            registro_passagem_id=passagem.id,
            tipo_infracao=m["tipo_infracao"],
            valor=m["valor"],
            gravidade=m["gravidade"]
        )
        db.add(multa)
        multas_salvas.append(m)

    # Commita toda a transação no banco (passagem + multas de forma atômica)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erro de concorrência ao gravar no banco: {str(e)}")

    # 5. Cruzamento de dados de veículos (Verifica se está cadastrado)
    veiculo_info = db.query(Veiculo).filter(Veiculo.placa == placa).first()
    veiculo_dados = veiculo_info.to_dict() if veiculo_info else {
        "placa": placa,
        "modelo": "Não Cadastrado (Possível Placa Fria ou Clone)",
        "cor": "Desconhecida",
        "proprietario": "Desconhecido"
    }

    return {
        "status": "sucesso",
        "registro_id": passagem.id,
        "instancia_servidor": INSTANCE_NAME,
        "tempo_computacional_ms": tempo_ia_ms,
        "camera": camera.to_dict(),
        "veiculo": veiculo_dados,
        "detections": detections,
        "multas": multas_salvas
    }

@router.get("/cameras")
def listar_cameras(db: Session = Depends(get_db)):
    """Retorna todas as câmeras cadastradas."""
    cameras = db.query(Camera).all()
    return [c.to_dict() for c in cameras]

@router.get("/multas")
def listar_multas(limit: int = 50, db: Session = Depends(get_db)):
    """Retorna a lista das últimas multas aplicadas no trânsito."""
    multas = db.query(Multa).order_by(Multa.timestamp.desc()).limit(limit).all()
    return [m.to_dict() for m in multas]

@router.get("/estatisticas")
def obter_estatisticas(db: Session = Depends(get_db)):
    """
    Retorna as estatísticas agregadas de passagens, multas e a distribuição
    de processamento entre as instâncias do servidor (vital para apresentar no trabalho!).
    """
    total_passagens = db.query(RegistroPassagem).count()
    total_multas = db.query(Multa).count()

    # Total por tipo de infração
    multas_por_tipo = db.query(
        Multa.tipo_infracao, func.count(Multa.id)
    ).group_by(Multa.tipo_infracao).all()
    dist_multas = {tipo: qtd for tipo, qtd in multas_por_tipo}

    # Distribuição de carga por instância da API
    carga_por_instancia = db.query(
        RegistroPassagem.instancia_processamento, func.count(RegistroPassagem.id)
    ).group_by(RegistroPassagem.instancia_processamento).all()
    
    dist_carga = {inst: qtd for inst, qtd in carga_por_instancia}

    # Tempo médio de processamento
    tempo_medio = db.query(func.avg(RegistroPassagem.tempo_processamento_ms)).scalar() or 0.0

    return {
        "total_passagens": total_passagens,
        "total_multas": total_multas,
        "tempo_medio_processamento_ms": round(float(tempo_medio), 2),
        "distribuicao_multas": dist_multas,
        "distribuicao_carga_servidores": dist_carga
    }
