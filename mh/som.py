# Áudio: leitura da narração, sincronia (Whisper ou pausas), trilha + efeitos sintetizados e mixagem
import json, math, os, re, subprocess, unicodedata, difflib
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
_rng = np.random.default_rng(3)

# ------------------------------------------------------------ leitura
def carregar(caminho):
    """Lê qualquer formato (ogg do Telegram, mp3, m4a, wav) -> mono float32 44.1 kHz"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", caminho, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def envelope(voz, fps=30):
    """volume da voz por frame (0..1) — usado para mexer a boca dos personagens"""
    n = int(len(voz) / SR * fps) + 1; hop = SR // fps
    e = np.array([np.sqrt(np.mean(voz[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(voz) else 0 for i in range(n)])
    return np.clip(e / (np.percentile(e, 95) + 1e-6), 0, 1)

# ------------------------------------------------------------ sincronia
def _norm(p):
    p = unicodedata.normalize("NFD", p.lower()); p = "".join(ch for ch in p if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]", "", p)

def _num_para_texto(palavras):
    return palavras  # números já vêm por extenso na narração; a legenda pode mostrar dígitos

def alinhar(voz, falas, idioma="pt", modelo="small"):
    """Retorna ([(ini, fim)] por fala, método). Tenta Whisper (palavra a palavra); se falhar, usa as pausas."""
    import traceback
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel(modelo, device="cpu", compute_type="int8")
        # o Whisper aceita o áudio direto como array float32 mono 16 kHz
        from scipy.signal import resample_poly
        audio16 = resample_poly(voz, 16000, SR).astype(np.float32)
        segs, _ = m.transcribe(audio16, language=idioma, word_timestamps=True, vad_filter=False)
        rec = []
        for sg in segs:
            for w in (getattr(sg, "words", None) or []):
                if w.start is None or w.end is None: continue
                rec.append((w.word, float(w.start), float(w.end)))
        if len(rec) < 3: raise RuntimeError("transcrição vazia")
        return _alinhar_palavras(rec, falas), "whisper"
    except Exception as e:
        erro = traceback.format_exc().strip().splitlines()
        return _alinhar_pausas(voz, falas), f"pausas ({type(e).__name__}: {e}) | {' / '.join(erro[-3:])[:400]}"

def _alinhar_palavras(rec, falas):
    """casa as palavras do roteiro com as reconhecidas pelo Whisper"""
    rw = [_norm(w) for w, _, _ in rec]
    sw, dono = [], []
    for i, f in enumerate(falas):
        for w in f.split():
            if _norm(w): sw.append(_norm(w)); dono.append(i)
    tempo = [None] * len(sw)
    for a, b, n in difflib.SequenceMatcher(None, sw, rw, autojunk=False).get_matching_blocks():
        for k in range(n): tempo[a + k] = (rec[b + k][1], rec[b + k][2])
    # interpola palavras sem correspondência
    idx = [i for i, x in enumerate(tempo) if x]
    for i in range(len(tempo)):
        if tempo[i] is None:
            prev = max([j for j in idx if j < i], default=None); nxt = min([j for j in idx if j > i], default=None)
            if prev is None and nxt is None: tempo[i] = (0, 0.3)
            elif prev is None: tempo[i] = (tempo[nxt][0] - .3 * (nxt - i), tempo[nxt][0] - .3 * (nxt - i) + .25)
            elif nxt is None: tempo[i] = (tempo[prev][1] + .3 * (i - prev) - .25, tempo[prev][1] + .3 * (i - prev))
            else:
                k = (i - prev) / (nxt - prev); t0 = tempo[prev][1] + (tempo[nxt][0] - tempo[prev][1]) * k
                tempo[i] = (t0, t0 + .2)
    out = []
    for i in range(len(falas)):
        ts = [tempo[j] for j in range(len(sw)) if dono[j] == i]
        out.append((max(0, ts[0][0]), ts[-1][1]) if ts else (out[-1][1] if out else 0, (out[-1][1] if out else 0) + 1))
    return out

def _alinhar_pausas(voz, falas):
    """sem modelo: acha as pausas da fala e escolhe as que melhor separam as falas (pelo tamanho do texto)"""
    hop = int(SR * .01); n = len(voz) // hop
    rms = np.array([np.sqrt(np.mean(voz[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    rms = np.convolve(rms, np.ones(5) / 5, mode="same")
    thr = max(np.percentile(rms, 95) * .08, 1e-4); voz_on = rms > thr
    on = np.where(voz_on)[0]
    if len(on) == 0: return [(0, 1)] * len(falas)
    ini, fim = on[0] * .01, on[-1] * .01
    gaps = []; i = on[0]
    while i < on[-1]:
        if not voz_on[i]:
            j = i
            while j < n and not voz_on[j]: j += 1
            if (j - i) * .01 >= .16: gaps.append((i * .01, j * .01))
            i = j
        else: i += 1
    N = len(falas)
    pesos = np.array([len(f) + 8 for f in falas], float); cum = np.cumsum(pesos)[:-1] / pesos.sum()
    esperado = ini + cum * (fim - ini)
    G = len(gaps)
    if G < N - 1 or N == 1:   # poucas pausas: divide proporcionalmente
        bnd = list(esperado); return [((ini if k == 0 else bnd[k - 1]), (fim if k == N - 1 else bnd[k])) for k in range(N)]
    centros = [(a + b) / 2 for a, b in gaps]; larg = [b - a for a, b in gaps]
    # programação dinâmica: escolhe N-1 pausas em ordem, perto do esperado, preferindo pausas longas
    K = N - 1; INF = 1e18
    custo = lambda k, g: (centros[g] - esperado[k]) ** 2 - .6 * larg[g]
    dp = np.full((K, G), INF); pai = np.full((K, G), -1)
    for g in range(G): dp[0, g] = custo(0, g)
    for k in range(1, K):
        melhor, arg = INF, -1
        for g in range(G):
            if g - 1 >= 0 and dp[k - 1, g - 1] < melhor: melhor, arg = dp[k - 1, g - 1], g - 1
            if arg >= 0: dp[k, g] = melhor + custo(k, g); pai[k, g] = arg
    g = int(np.argmin(dp[K - 1])); esc = [g]
    for k in range(K - 1, 0, -1): g = int(pai[k, g]); esc.append(g)
    esc = esc[::-1]; out = []
    for k in range(N):
        a = ini if k == 0 else gaps[esc[k - 1]][1]
        b = fim if k == N - 1 else gaps[esc[k]][0]
        out.append((a, b))
    return out

def tempos_palavras(ini, fim, texto):
    """divide o tempo de uma fala entre as palavras (proporcional ao tamanho)"""
    ws = texto.split(); pes = [len(w) + 2 for w in ws]; tot = sum(pes); t = ini; out = []
    for w, p in zip(ws, pes): d = (fim - ini) * p / tot; out.append((w, t, t + d)); t += d
    return out

# ------------------------------------------------------------ síntese
def _tt(d): return np.arange(int(d * SR)) / SR
def lp(x, fc, o=2): b, a = butter(o, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, o=2): b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def _noise(d): return _rng.standard_normal(int(d * SR))
def _add(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf): return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x * g

def sfx(nome):
    """biblioteca de efeitos sonoros sintetizados"""
    if nome == "whoosh":
        d = .6; x = _noise(d); n = len(x); k = np.sin(np.pi * np.arange(n) / n)
        return (lp(x, 600) * (1 - k) + bp(x, 1500, 4500) * k) * k ** 2 * .45
    if nome == "boom":
        d = 1.6; x = _tt(d); f = 40 + 90 * np.exp(-x * 6)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 2.2) + lp(_noise(d), 400) * .3 * np.exp(-x * 5)
    if nome == "riser":
        d = 1.4; x = _tt(d); f = 200 * (8 ** (x / d))
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + hp(_noise(d), 2000) * .5 * (x / d) ** 2) * (x / d) ** 1.5
    if nome == "brilho":
        out = np.zeros(int(1.5 * SR))
        for _ in range(40):
            f = _rng.uniform(2000, 6000); st = _rng.uniform(0, 1.2); x = _tt(.3); _add(out, np.sin(2 * np.pi * f * x) * np.exp(-x * 14), st, .06)
        return out
    if nome == "tique":
        x = _tt(.04); return hp(_noise(.04), 1500) * np.exp(-x * 150) * .6 + np.sin(2 * np.pi * 2200 * x) * np.exp(-x * 120) * .4
    if nome == "pop":
        x = _tt(.12); f = 300 + 900 * np.exp(-x * 40); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 30) * .6
    if nome == "tensao":   # "tan-tan" dramático
        out = np.zeros(int(1.6 * SR))
        for i, n in enumerate((45, 44)):
            x = _tt(.55 * (1.8 if i else 1)); saw = sum(np.sin(2 * np.pi * hz(n) * k * x) / k for k in range(1, 9))
            _add(out, lp(saw, 900) * np.exp(-x * 2.5), i * .55, .45)
        return out
    if nome == "impacto":
        x = _tt(1.2); saw = sum(np.sin(2 * np.pi * hz(33) * k * x) / k for k in range(1, 9))
        return lp(saw, 700) * np.exp(-x * 2) * .5 + sfx("boom") [:len(x)] * .6
    if nome == "sino":
        x = _tt(2); return sum(np.sin(2 * np.pi * 1320 * r * x) * np.exp(-x * (2 + r)) / (1 + r) for r in (1, 2.76, 5.4)) * .4
    if nome == "glitch":
        x = _tt(.5); sq = np.sign(np.sin(2 * np.pi * 520 * x)); g = np.sin(2 * np.pi * 23 * x) > 0
        return lp(sq * g, 4000) * np.exp(-x * 4) * .25
    if nome == "passos":
        out = np.zeros(int(1.4 * SR))
        for j in range(4): x = _tt(.15); _add(out, lp(_noise(.15), 600) * np.exp(-x * 35), j * .33, .5)
        return out
    if nome == "ondas":
        d = 4; x = _tt(d); return lp(_noise(d), 700) * (.5 + .5 * np.sin(2 * np.pi * .25 * x)) ** 2 * np.minimum(1, np.minimum(x, d - x)) * .3
    if nome == "multidao":
        d = 3; x = _tt(d); return bp(_noise(d), 300, 2500) * (.6 + .4 * np.sin(2 * np.pi * 1.3 * x)) * np.minimum(1, np.minimum(x, d - x)) * .25
    if nome == "risada":
        out = np.zeros(int(1.2 * SR))
        for j in range(5):
            x = _tt(.14); f = 320 - j * 12; _add(out, (np.sin(2 * np.pi * f * x) + .5 * np.sin(4 * np.pi * f * x)) * np.sin(np.pi * x / .14), j * .19, .3)
        return out
    if nome == "dinheiro":
        x = _tt(.6); return sum(np.sin(2 * np.pi * f * x) * np.exp(-x * 7) for f in (2093, 2637, 3136)) * .2 + sfx("pop")[:len(x)] * 0
    if nome == "erro":
        x = _tt(.5); return np.sign(np.sin(2 * np.pi * 180 * x)) * np.exp(-x * 4) * .15
    if nome == "acerto":
        out = np.zeros(int(.8 * SR))
        for i, f in enumerate((880, 1320)): x = _tt(.4); _add(out, np.sin(2 * np.pi * f * x) * np.exp(-x * 8), i * .12, .3)
        return out
    if nome == "batida_coracao":
        out = np.zeros(int(1.0 * SR))
        for k, f0 in ((0, 55), (.22, 60)):
            x = _tt(.35); f = f0 * (1 + 2 * np.exp(-x * 30)); _add(out, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 12), k, .8)
        return out
    raise KeyError(f"efeito desconhecido: {nome}")

SFX = ["whoosh", "boom", "riser", "brilho", "tique", "pop", "tensao", "impacto", "sino", "glitch", "passos", "ondas",
       "multidao", "risada", "dinheiro", "erro", "acerto", "batida_coracao"]

HUMORES = {
    # acordes (notas MIDI), bpm do pulso, brilho do trêmolo
    "suspense": ([(57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 56, 59)], 72, 1.0),
    "misterio": ([(57, 60, 63), (56, 59, 62), (54, 57, 61), (53, 56, 60)], 60, 1.2),
    "epico":    ([(50, 57, 62), (46, 53, 58), (48, 55, 60), (45, 52, 57)], 90, .6),
    "alegre":   ([(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)], 100, 0),
    "triste":   ([(57, 60, 64), (55, 59, 62), (53, 57, 60), (52, 55, 59)], 55, .5),
}

def musica(dur, humor="suspense"):
    acordes, bpm, trem = HUMORES.get(humor, HUMORES["suspense"])
    N = int(dur * SR); t = np.arange(N) / SR; mus = np.zeros(N)
    raiz = acordes[0][0] - 24
    drone = sum(np.sin(2 * np.pi * hz(raiz) * k * t * (1 + .002 * d)) / k for k in (1, 2, 3) for d in (-1, 1))
    mus += lp(drone, 300) * .16 * (.75 + .25 * np.sin(2 * np.pi * .11 * t))
    bar = 4.2
    for i in range(int(dur / bar) + 1):
        ch = acordes[i % 4]; x = _tt(bar + 1.5)
        s = sum(np.sin(2 * np.pi * hz(n) * x * (1 + .003 * d)) + .3 * np.sin(4 * np.pi * hz(n) * x) for n in ch for d in (-1, 0, 1))
        e = np.minimum(1, x / 1.2) * np.minimum(1, (bar + 1.5 - x) / 1.5)
        _add(mus, lp(s, 1400) * e * .035, i * bar)
    if trem: mus += lp(np.sin(2 * np.pi * hz(acordes[0][2] + 12) * t) * (.5 + .5 * np.sin(2 * np.pi * 9 * t)), 3000) * .018 * trem * np.clip((t - 4) / 6, 0, 1)
    beat = 60 / bpm; k = 0.0
    while k < dur - 1:
        x = _tt(.35); f = 55 * (1 + 2 * np.exp(-x * 30)); th = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 12)
        _add(mus, th, k, .2); _add(mus, th, k + .22, .12); k += beat
    if humor == "alegre":   # pluck animado
        k = 0.0; notas = [n + 12 for n in acordes[0]] + [acordes[0][1] + 12]
        while k < dur - .5:
            ch = acordes[int(k / bar) % 4]; n = ch[int(k / (beat / 2)) % 3] + 12; x = _tt(.25)
            _add(mus, np.sin(2 * np.pi * hz(n) * x) * np.exp(-x * 14), k, .05); k += beat / 2
    return mus

def mixar(voz, dur, eventos, humor="suspense", vol_musica=1.0):
    """voz: array; eventos: [(tempo, nome_sfx, ganho)] -> estéreo float32"""
    N = int(dur * SR); voz = np.pad(voz[:N], (0, max(0, N - len(voz))))
    mus = musica(dur, humor)
    fx = np.zeros(N)
    for t0, nome, g in eventos:
        try: _add(fx, sfx(nome), t0, g)
        except KeyError: pass
    ve = lp(np.abs(voz), 8, 1); ve = np.clip(ve / (ve.max() * .25 + 1e-9), 0, 1)
    t = np.arange(N) / SR; fade = np.clip((dur - t) / 1.2, 0, 1) * np.clip(t / .8, 0, 1)
    mix = mus * (1 - .45 * ve) * fade * vol_musica + fx * .8 + voz * 1.35
    mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix *= .95 / (np.abs(mix).max() + 1e-9)
    return np.stack([mix, mix], 1).astype(np.float32)
