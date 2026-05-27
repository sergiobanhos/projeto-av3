FROM python:3.10-slim

# Evita que o Python escreva arquivos .pyc no disco
ENV PYTHONDONTWRITEBYTECODE 1
# Evita que o Python faça buffer das saídas stdout e stderr
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# Instala bibliotecas do sistema necessárias para OpenCV e processamento de imagem (essenciais para YOLOv8)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copia os arquivos de requisitos e instala as dependências
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copia toda a aplicação para o container
COPY . /app/

# Expõe a porta interna utilizada pela API FastAPI
EXPOSE 8000

# Executa o servidor uvicorn apontando para a aplicação principal
CMD ["uvicorn", "server.main:app", "--host", "0.0.0.0", "--port", "8000"]
