# API HTTP do motor de render + bot do Telegram (mh/bot.py).
#   POST /render            (multipart: roteiro=<json texto ou arquivo>, audio=<arquivo>)  -> {"job": "..."}
#   GET  /status/<job>      -> {"status": "na_fila|renderizando|pronto|erro", "etapa": "...", "relatorio": {...}}
#   GET  /arquivo/<job>/<nome>   (video.mp4, capa.png, legenda.srt, relatorio.json)
# Proteção: cabeçalho  X-Token: <valor da variável MH_TOKEN>
import json, os, shutil, threading, queue, uuid, traceback
from flask import Flask, request, jsonify, send_from_directory, abort
from mh.motor import renderizar
from mh.validar import corrigir_roteiro
from mh import bot

PASTA = os.environ.get("MH_PASTA", "/dados/jobs"); TOKEN = os.environ.get("MH_TOKEN", "")
os.makedirs(PASTA, exist_ok=True)
VERSAO = os.environ.get("MH_COMMIT", "v9")   # código do commit do GitHub em uso
app = Flask(__name__); fila = queue.Queue(); JOBS = {}

def _auth():
    # sem senha configurada o motor recusa tudo (evita ficar aberto na internet)
    if not TOKEN: abort(503, "Configure a variável MH_TOKEN")
    if request.headers.get("X-Token") != TOKEN: abort(401)

def trabalhador():
    while True:
        job = fila.get(); d = os.path.join(PASTA, job); JOBS[job]["status"] = "renderizando"
        aviso = JOBS[job].get("aviso")
        try:
            rel = renderizar(os.path.join(d, "roteiro.json"), os.path.join(d, JOBS[job]["audio"]), d,
                             processos=int(os.environ.get("MH_PROCESSOS", "2")), progresso=lambda m: JOBS[job].update(etapa=m))
            JOBS[job].update(status="pronto", relatorio=rel)
            if aviso:
                try: bot.entregar(d, aviso, relatorio=rel)
                except Exception: traceback.print_exc()
        except Exception as e:
            JOBS[job].update(status="erro", erro=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-2000:])
            if aviso:
                try: bot.entregar(d, aviso, erro=JOBS[job]["erro"])
                except Exception: traceback.print_exc()
        json.dump({k: v for k, v in JOBS[job].items() if k != "aviso"}, open(os.path.join(d, "job.json"), "w"), ensure_ascii=False)
        fila.task_done()

@app.post("/render")
def render():
    _auth(); job = uuid.uuid4().hex[:12]; d = os.path.join(PASTA, job); os.makedirs(d)
    rot = request.files.get("roteiro"); txt = rot.read().decode("utf-8") if rot else request.form.get("roteiro", "")
    try: json.loads(txt)
    except Exception as e: return jsonify(erro=f"roteiro não é um JSON válido: {e}"), 400
    open(os.path.join(d, "roteiro.json"), "w", encoding="utf-8").write(txt)
    a = request.files.get("audio")
    if not a: return jsonify(erro="faltou o arquivo 'audio'"), 400
    nome = "narracao" + (os.path.splitext(a.filename or "")[1] or ".ogg"); a.save(os.path.join(d, nome))
    JOBS[job] = {"status": "na_fila", "etapa": "", "audio": nome}; fila.put(job)
    return jsonify(job=job, posicao_na_fila=fila.qsize())

@app.get("/status/<job>")
def status(job):
    _auth()
    if job not in JOBS:
        f = os.path.join(PASTA, job, "job.json")
        if os.path.exists(f): JOBS[job] = json.load(open(f))
        else: abort(404)
    j = {k: v for k, v in JOBS[job].items() if k not in ("trace", "aviso")}
    if j.get("status") == "pronto":
        base = request.host_url.rstrip("/")
        j["links"] = {n: f"{base}/arquivo/{job}/{n}" for n in ("video.mp4", "capa.png", "legenda.srt", "relatorio.json")}
    return jsonify(j)

@app.get("/arquivo/<job>/<nome>")
def arquivo(job, nome):
    _auth()
    if nome not in ("video.mp4", "capa.png", "legenda.srt", "relatorio.json"): abort(404)
    return send_from_directory(os.path.join(PASTA, job), nome)

def enfileirar(roteiro, caminho_audio, aviso=None):
    """usado pelo bot do Telegram: cria um job a partir de um roteiro (dict) e de um áudio já baixado"""
    job = uuid.uuid4().hex[:12]; d = os.path.join(PASTA, job); os.makedirs(d)
    roteiro, _ = corrigir_roteiro(roteiro)
    json.dump(roteiro, open(os.path.join(d, "roteiro.json"), "w", encoding="utf-8"), ensure_ascii=False)
    nome = "narracao" + (os.path.splitext(caminho_audio)[1] or ".ogg"); shutil.move(caminho_audio, os.path.join(d, nome))
    JOBS[job] = {"status": "na_fila", "etapa": "", "audio": nome, "aviso": aviso}; fila.put(job)
    return job, fila.qsize()

@app.get("/saude")
def saude(): return jsonify(ok=True, fila=fila.qsize(), versao=VERSAO, bot=bool(bot.TOKEN), ia=bool(bot.OPENAI_KEY))

threading.Thread(target=trabalhador, daemon=True).start()
bot.iniciar(enfileirar, ocupado=lambda: fila.unfinished_tasks > 0, versao=VERSAO)   # liga o bot do Telegram se MH_TELEGRAM_TOKEN estiver configurado
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8090")))
