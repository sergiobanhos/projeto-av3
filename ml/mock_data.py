import os
from PIL import Image, ImageDraw

def ensure_mock_assets(target_dir="assets"):
    """
    Garante que a pasta assets existirá e conterá imagens JPG sintéticas válidas
    para o simulador enviar nas requisições HTTP da API.
    Isso evita problemas de download ou arquivos corrompidos.
    """
    # Resolve caminhos relativos ao diretório raiz do projeto
    current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assets_path = os.path.join(current_dir, target_dir)

    if not os.path.exists(assets_path):
        os.makedirs(assets_path)
        print(f"[*] Criando diretório de assets em: {assets_path}")

    # Cores dos carros simulados
    cores_carros = [
        ("vermelho", (220, 20, 60)),
        ("azul", (30, 144, 255)),
        ("verde", (46, 139, 87))
    ]

    for index, (nome, cor) in enumerate(cores_carros, start=1):
        file_name = f"veiculo_teste_{index}.jpg"
        full_path = os.path.join(assets_path, file_name)

        if not os.path.exists(full_path):
            try:
                # Cria uma imagem 640x480 pixels
                # Fundo: Céu (Azul claro)
                img = Image.new("RGB", (640, 480), color=(135, 206, 250))
                draw = ImageDraw.Draw(img)

                # Pista / Asfalto (Cinza)
                draw.rectangle([0, 280, 640, 480], fill=(40, 40, 40))
                
                # Faixa amarela contínua no meio da estrada
                draw.rectangle([0, 370, 640, 380], fill=(255, 215, 0))

                # Corpo do Carro (Retângulo Principal)
                draw.rectangle([180, 200, 460, 340], fill=cor)

                # Teto do Carro (Retângulo Superior)
                draw.rectangle([230, 130, 410, 200], fill=(200, 200, 200)) # Cor metálica cinza
                
                # Janelas (Vidros escuros)
                draw.rectangle([245, 140, 310, 190], fill=(30, 30, 30))
                draw.rectangle([330, 140, 395, 190], fill=(30, 30, 30))

                # Rodas (Círculos pretos com calotas cinzas)
                draw.ellipse([200, 310, 270, 380], fill=(0, 0, 0))
                draw.ellipse([215, 325, 255, 365], fill=(120, 120, 120))
                
                draw.ellipse([370, 310, 440, 380], fill=(0, 0, 0))
                draw.ellipse([385, 325, 425, 365], fill=(120, 120, 120))

                # Faróis (Amarelos)
                draw.rectangle([180, 220, 195, 250], fill=(255, 255, 0))
                draw.rectangle([445, 220, 460, 250], fill=(255, 255, 0))

                # Salva a imagem no disco
                img.save(full_path, "JPEG")
                print(f"[+] Imagem sintética criada com sucesso: {full_path}")
            except Exception as e:
                print(f"[!] Falha ao gerar imagem de mock para {nome}: {e}")
        else:
            # Imagem já existe
            pass

    # Retorna uma lista de caminhos absolutos das imagens criadas
    return [os.path.join(assets_path, f"veiculo_teste_{i}.jpg") for i in range(1, 4)]
