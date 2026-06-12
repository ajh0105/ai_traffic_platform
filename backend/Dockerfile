FROM python:3.11-slim
WORKDIR /app

# OpenCV headless + psycopg2 빌드 의존성
RUN apt-get update && apt-get install -y \
    libpq-dev gcc \
    libglib2.0-0 libgomp1 libgl1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
# CPU 전용 PyTorch 먼저 설치 (CUDA 버전 제외 → 이미지 ~4 GB 절감)
RUN pip install --no-cache-dir torch torchvision \
    --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
