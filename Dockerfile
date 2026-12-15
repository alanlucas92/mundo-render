# Motor de render do Mundo Hipotético
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libgl1 libegl1 libfontconfig1 libsndfile1 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# baixa o modelo do Whisper já na construção da imagem (sincronia palavra a palavra)
RUN python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
COPY . .
ENV MH_PASTA=/dados/jobs PORT=8090 MH_PROCESSOS=2 PYTHONUNBUFFERED=1
EXPOSE 8090
# 1 worker (a fila fica em memória) com várias threads para responder status enquanto renderiza
CMD ["gunicorn", "-w", "1", "-k", "gthread", "--threads", "4", "--timeout", "120", "-b", "0.0.0.0:8090", "servidor:app"]
