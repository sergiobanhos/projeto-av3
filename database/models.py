from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database.connection import Base

class Camera(Base):
    """
    Representa uma câmera inteligente de trânsito cadastrada na cidade.
    Contém a via onde está instalada e os limites para a validação das multas.
    """
    __tablename__ = "cameras"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(50), unique=True, nullable=False, index=True) # Ex: "CAM-CENTRO-01"
    localizacao = Column(String(200), nullable=False)                    # Ex: "Av. Paulista, altura 1000 - Centro"
    limite_velocidade = Column(Integer, nullable=False, default=60)      # Limite em km/h

    # Relacionamento com as passagens capturadas por esta câmera
    passagens = relationship("RegistroPassagem", back_populates="camera")

    def to_dict(self):
        return {
            "id": self.id,
            "codigo": self.codigo,
            "localizacao": self.localizacao,
            "limite_velocidade": self.limite_velocidade
        }


class Veiculo(Base):
    """
    Tabela de cadastro nacional/municipal de veículos.
    Utilizada para cruzamento de dados a partir da leitura da placa da câmera.
    """
    __tablename__ = "veiculos"

    placa = Column(String(10), primary_key=True, index=True) # Ex: "ABC1D23"
    modelo = Column(String(100), nullable=False)            # Ex: "Civic"
    cor = Column(String(50), nullable=False)               # Ex: "Preto"
    proprietario = Column(String(150), nullable=False)      # Ex: "João da Silva"

    def to_dict(self):
        return {
            "placa": self.placa,
            "modelo": self.modelo,
            "cor": self.cor,
            "proprietario": self.proprietario
        }


class RegistroPassagem(Base):
    """
    Registra toda e qualquer passagem de veículo capturada pelas câmeras.
    Salva dados computacionais importantes para a análise de Computação Distribuída,
    como o ID da instância do servidor que processou e o tempo gasto.
    """
    __tablename__ = "registros_passagem"

    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(Integer, ForeignKey("cameras.id"), nullable=False)
    placa = Column(String(10), nullable=False, index=True) # Placa identificada pelo OCR
    velocidade_aferida = Column(Integer, nullable=False)  # Velocidade detectada pelo sensor em km/h
    sinal_vermelho_ativo = Column(Boolean, default=False) # Se o sinal estava vermelho no momento
    
    # Métricas de Sistemas Distribuídos
    instancia_processamento = Column(String(100), nullable=False) # Qual réplica da API processou (ex: "api-replica-2")
    tempo_processamento_ms = Column(Integer, nullable=False)      # Tempo decorrido de inferência + persistência
    
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Relacionamentos
    camera = relationship("Camera", back_populates="passagens")
    multa = relationship("Multa", back_populates="passagem", uselist=False, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "camera_id": self.camera_id,
            "placa": self.placa,
            "velocidade_aferida": self.velocidade_aferida,
            "sinal_vermelho_ativo": self.sinal_vermelho_ativo,
            "instancia_processamento": self.instancia_processamento,
            "tempo_processamento_ms": self.tempo_processamento_ms,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "camera_codigo": self.camera.codigo if self.camera else None,
            "camera_localizacao": self.camera.localizacao if self.camera else None
        }


class Multa(Base):
    """
    Armazena as infrações geradas quando as regras de trânsito são descumpridas:
    - Excesso de velocidade (velocidade aferida > limite + 7% tolerância)
    - Avanço de sinal vermelho
    """
    __tablename__ = "multas"

    id = Column(Integer, primary_key=True, index=True)
    registro_passagem_id = Column(Integer, ForeignKey("registros_passagem.id"), nullable=False)
    tipo_infracao = Column(String(100), nullable=False) # Ex: "EXCESSO_VELOCIDADE", "AVANCO_SINAL_VERMELHO"
    valor = Column(Float, nullable=False)               # Valor financeiro da infração
    gravidade = Column(String(50), nullable=False)      # Ex: "Gravíssima", "Média"
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Relacionamento de volta para a passagem que originou a multa
    passagem = relationship("RegistroPassagem", back_populates="multa")

    def to_dict(self):
        return {
            "id": self.id,
            "registro_passagem_id": self.registro_passagem_id,
            "tipo_infracao": self.tipo_infracao,
            "valor": self.valor,
            "gravidade": self.gravidade,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "placa": self.passagem.placa if self.passagem else None,
            "velocidade": self.passagem.velocidade_aferida if self.passagem else None,
            "camera_codigo": self.passagem.camera.codigo if self.passagem and self.passagem.camera else None
        }
