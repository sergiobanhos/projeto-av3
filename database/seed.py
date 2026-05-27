import random
from sqlalchemy.orm import Session
from database.connection import Base, engine, SessionLocal
from database.models import Camera, Veiculo

# Câmeras padrão com localizações e limites de velocidade realistas
CAMEARS_SEED = [
    {"codigo": "CAM-AV-PAULISTA-01", "localizacao": "Av. Paulista, alt. 1500 - Consolação", "limite_velocidade": 60},
    {"codigo": "CAM-MARGINAL-TIETE-02", "localizacao": "Marginal Tietê, Próx. Ponte das Bandeiras - Pista Local", "limite_velocidade": 70},
    {"codigo": "CAM-MARGINAL-PINHEIROS-03", "localizacao": "Marginal Pinheiros, Pista Expressa, km 12 - Sul", "limite_velocidade": 90},
    {"codigo": "CAM-RUA-FLORES-04", "localizacao": "Rua das Flores, alt. 250 - Zona Residencial", "limite_velocidade": 40},
    {"codigo": "CAM-CRUZAMENTO-CENTRO-05", "localizacao": "Av. São João x Ipiranga - Cruzamento Semafórico", "limite_velocidade": 50},
]

# Lista de veículos realistas para alimentar o banco nacional fictício de trânsito
VEICULOS_SEED = [
    {"placa": "ABC1D23", "modelo": "Toyota Corolla", "cor": "Prata", "proprietario": "Carlos Alberto Silva"},
    {"placa": "XYZ9K87", "modelo": "Honda Civic", "cor": "Preto", "proprietario": "Mariana Souza Oliveira"},
    {"placa": "MNO4B56", "modelo": "Fiat Uno Mile", "cor": "Vermelho", "proprietario": "José dos Santos Lima"},
    {"placa": "KJG5F32", "modelo": "Volkswagen Gol", "cor": "Branco", "proprietario": "Patrícia Ribeiro Costa"},
    {"placa": "QWE0Z12", "modelo": "Chevrolet Onix", "cor": "Cinza", "proprietario": "Lucas Fernandes Almeida"},
    {"placa": "PLM3Y45", "modelo": "Jeep Compass", "cor": "Azul Marinho", "proprietario": "Fernanda Lima Rezende"},
    {"placa": "VTR7X89", "modelo": "Ford Ka", "cor": "Preto", "proprietario": "Roberto Carlos Rocha"},
    {"placa": "JHG8W76", "modelo": "Hyundai HB20", "cor": "Prata", "proprietario": "Aline Teixeira Barbosa"},
    {"placa": "NXZ2M34", "modelo": "BMW 320i", "cor": "Azul", "proprietario": "Bruno Ramos Siqueira"},
    {"placa": "KLO9H56", "modelo": "Renault Sandero", "cor": "Branco", "proprietario": "Gabriela Santos Pires"},
]

# Gerador auxiliar para criar placas adicionais se a simulação precisar de mais carros
modelos_carros = [
    ("Fiat Argo", "Cinza"), ("Chevrolet Tracker", "Vinho"), 
    ("Volkswagen T-Cross", "Branco"), ("Toyota Hilux", "Preto"),
    ("Honda Fit", "Prata"), ("Nissan Kicks", "Grafite"),
    ("Hyundai Creta", "Marrom"), ("Renault Kwid", "Laranja")
]
nomes_proprietarios = [
    "Marcos", "Eduardo", "Sandra", "Beatriz", "Ricardo", "Vanessa", "Guilherme", 
    "Juliana", "Thiago", "Camila", "Rodrigo", "Letícia", "Felipe", "Daniela"
]
sobrenomes = [
    "Santos", "Oliveira", "Souza", "Silva", "Pereira", "Alves", "Ferreira", 
    "Rodrigues", "Gomes", "Martins", "Araújo", "Melo", "Barbosa", "Cardoso"
]

def generate_random_plate():
    """Gera uma placa no padrão Mercosul (AAA1A23)"""
    leiras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    numeros = "0123456789"
    return (
        random.choice(leiras) + random.choice(leiras) + random.choice(leiras) +
        random.choice(numeros) + random.choice(leiras) + random.choice(numeros) + random.choice(numeros)
    )

def generate_dynamic_vehicles(count=40):
    """Gera dados adicionais de veículos para tornar o banco bem volumoso"""
    veiculos = []
    placas_usadas = {v["placa"] for v in VEICULOS_SEED}
    
    while len(veiculos) < count:
        placa = generate_random_plate()
        if placa in placas_usadas:
            continue
        placas_usadas.add(placa)
        modelo, cor = random.choice(modelos_carros)
        proprietario = f"{random.choice(nomes_proprietarios)} {random.choice(sobrenomes)} {random.choice(sobrenomes)}"
        veiculos.append({
            "placa": placa,
            "modelo": modelo,
            "cor": cor,
            "proprietario": proprietario
        })
    return veiculos

def seed_db(db: Session = None):
    """
    Cria as tabelas e preenche com dados iniciais (se estiverem vazios).
    Excelente para garantir que o projeto 'só funcione' logo no primeiro startup.
    """
    print("[*] Garantindo que todas as tabelas existem...")
    Base.metadata.create_all(bind=engine)
    
    close_db_at_end = False
    if db is None:
        db = SessionLocal()
        close_db_at_end = True

    try:
        # 1. Popula Câmeras
        if db.query(Camera).count() == 0:
            print("[+] Inserindo câmeras padrão de trânsito...")
            for cam in CAMEARS_SEED:
                db.add(Camera(**cam))
            db.commit()
            print(f"[+] {len(CAMEARS_SEED)} câmeras cadastradas com sucesso!")
        else:
            print("[~] Câmeras já cadastradas. Ignorando seed de câmeras.")

        # 2. Popula Veículos
        if db.query(Veiculo).count() == 0:
            print("[+] Inserindo veículos cadastrados no sistema...")
            
            # Insere os estáticos
            for v in VEICULOS_SEED:
                db.add(Veiculo(**v))
                
            # Insere gerados dinamicamente para aumentar o volume (total de 50 veículos cadastrados)
            dinamicos = generate_dynamic_vehicles(40)
            for v in dinamicos:
                db.add(Veiculo(**v))
                
            db.commit()
            print(f"[+] {len(VEICULOS_SEED) + len(dinamicos)} veículos cadastrados no sistema municipal!")
        else:
            print("[~] Veículos já cadastrados. Ignorando seed de veículos.")
            
    except Exception as e:
        db.rollback()
        print(f"[!] Erro ao popular o banco de dados: {e}")
        raise e
    finally:
        if close_db_at_end:
            db.close()

if __name__ == "__main__":
    # Permite rodar o seed de forma isolada direto pelo terminal
    from database.connection import init_db_with_retry
    if init_db_with_retry():
        seed_db()
