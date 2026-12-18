# Motor de render do Mundo Hipotético
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git ffmpeg libgl1 libegl1 libfontconfig1 libsndfile1 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# baixa o modelo do Whisper já na construção da imagem (sincronia palavra a palavra)
RUN python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
COPY . .
ENV MH_PASTA=/dados/jobs PORT=8090 MH_PROCESSOS=2 PYTHONUNBUFFERED=1
EXPOSE 8090
# iniciar.sh baixa a versão mais nova do GitHub e roda o servidor (1 worker, 4 threads).
# Para atualizar depois: comando /atualizar no Telegram (não precisa mexer na Hostinger).
RUN chmod +x /app/iniciar.sh
CMD ["/app/iniciar.sh"]
