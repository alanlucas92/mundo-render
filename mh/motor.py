# Motor de render: roteiro (JSON) + narração (áudio) -> video.mp4 + capa.png + legenda.srt + relatorio.json
# Uso:  python -m mh.motor roteiro.json narracao.ogg saida/
import json, math, os, random, subprocess, sys, time
from multiprocessing import Pool
import numpy as np, skia
import soundfile as sf
from .base import W, H, FPS, CHAO, C, P, R, clamp, ease, lerp, fonte, texto
from . import personagem as pg
from .cenarios import CEN
from .objetos import OBJ
from .capa import capa
from . import som

AMARELO, VERMELHO = "#FFC531", "#FF3B30"
MIN_DURACAO = 61.0      # monetização: parte precisa ter mais de 1 minuto

# ============================================================ preparo
def elenco(spec):
    """{"heroi": {"seed": 3, "feminino": false, ...}} -> {"heroi": Personagem}"""
    out = {}
    for nome, d in (spec or {}).items():
        d = dict(d); seed = d.pop("seed", abs(hash(nome)) % 9999)
        fem = d.pop("feminino", None); idade = d.pop("idade", None)
        if "acessorios" in d: d["acessorios"] = tuple(d["acessorios"])
        out[nome] = pg.aleatorio(seed, feminino=fem, idade=idade, nome=nome, **d)
    return out

def _por_fala(valor, k, padrao, par=False):
    """campos podem ser fixos ou uma lista com um valor por fala da cena.
    par=True: o valor normal já é uma lista de 2 (ex.: bracos ["baixo","apontar"]); por fala vira lista de listas."""
    if valor is None: return padrao
    if par:
        if isinstance(valor, list) and valor and isinstance(valor[0], (list, tuple)): return valor[min(k, len(valor) - 1)]
        return valor
    if isinstance(valor, list): return valor[min(k, len(valor) - 1)] if valor else padrao
    return valor

def montar_linha_do_tempo(roteiro, tempos, dur_total):
    """cada cena recebe [ini, fim] em segundos e a lista de falas com seus tempos"""
    cenas = roteiro["cenas"]; idx = 0; out = []
    for ci, cena in enumerate(cenas):
        fs = []
        for f in cena["falas"]:
            fs.append({**f, "ini": tempos[idx][0], "fim": tempos[idx][1], "i": idx}); idx += 1
        out.append({"cena": cena, "falas": fs, "i": ci})
    for ci, c in enumerate(out):
        c["ini"] = 0.0 if ci == 0 else max(0, c["falas"][0]["ini"] - .12)
    for ci, c in enumerate(out):
        c["fim"] = out[ci + 1]["ini"] if ci + 1 < len(out) else dur_total
    return out

def blocos_legenda(linha, idioma):
    """divide cada fala em blocos de até 3 palavras, com tempo"""
    blocos = []
    for c in linha:
        for f in c["falas"]:
            txt = f.get("legenda", f["texto"]).upper().split()
            grupos, cur = [], []
            for w in txt:
                cur.append(w)
                if len(cur) == 3 or (w[-1] in ",.?!:" and len(" ".join(cur)) > 5): grupos.append(cur); cur = []
            if cur:
                if grupos and len(" ".join(cur)) <= 4: grupos[-1] += cur
                else: grupos.append(cur)
            tot = sum(len(" ".join(g)) + 3 for g in grupos); t0 = f["ini"]; d = f["fim"] - f["ini"]
            am = [a.upper() for a in f.get("amarelo", [])]; vm = [v.upper() for v in f.get("vermelho", [])]
            for g in grupos:
                dd = d * (len(" ".join(g)) + 3) / tot
                blocos.append({"ini": t0, "fim": t0 + dd, "palavras": g, "am": am, "vm": vm}); t0 += dd
    for i in range(len(blocos) - 1): blocos[i]["fim"] = min(blocos[i + 1]["ini"], blocos[i]["fim"] + .6)
    return blocos

def _limpa(w): return w.strip(",.?!:;\"'…")

def desenhar_legenda(c, t, blocos, y=1300):
    for b in blocos:
        if b["ini"] <= t < b["fim"]:
            k = clamp((t - b["ini"]) / .12); sc = .82 + .18 * ease(k) + .05 * math.sin(k * math.pi)
            tam = 108; f = fonte(tam); sp = f.measureText(" "); ws = [f.measureText(w) for w in b["palavras"]]; tw = sum(ws) + sp * (len(ws) - 1)
            if tw > 960: tam *= 960 / tw; f = fonte(tam); sp = f.measureText(" "); ws = [f.measureText(w) for w in b["palavras"]]; tw = sum(ws) + sp * (len(ws) - 1)
            c.save(); c.translate(W / 2, y); c.scale(sc, sc); x = -tw / 2
            for w, ww in zip(b["palavras"], ws):
                cor = "#FFFFFF"
                if _limpa(w) in [_limpa(a) for a in b["am"]]: cor = AMARELO
                if _limpa(w) in [_limpa(v) for v in b["vm"]]: cor = VERMELHO
                c.drawString(w, x + 4, tam * .36 + 6, f, P(C("#000000", 110))); c.drawString(w, x, tam * .36, f, P("#000000", 16))
                c.drawString(w, x, tam * .36, f, P(cor)); x += ww + sp
            c.restore()

# ============================================================ desenho de um quadro
def _fala_ativa(cena_info, t):
    k = 0
    for j, f in enumerate(cena_info["falas"]):
        if t >= f["ini"] - .1: k = j
    return k

def desenhar_quadro(c, t, cena_info, ctx):
    cena = cena_info["cena"]; lt = t - cena_info["ini"]; d = max(.1, cena_info["fim"] - cena_info["ini"])
    k = _fala_ativa(cena_info, t)
    c.clear(C("#000000")); c.save()
    # ---- câmera
    cam = cena.get("camera", "zoom_in"); z = 1.0; sh = 0
    if cam == "zoom_in": z = 1 + .06 * lt / d
    elif cam == "zoom_out": z = 1.08 - .06 * lt / d
    elif cam == "zoom_rapido": z = 1 + .15 * (1 - ease(lt / .5))
    elif cam == "tremer": sh = 12
    for tr in cena.get("tremer_em", []):          # tremor pontual: índice da fala
        if tr < len(cena_info["falas"]):
            t0 = cena_info["falas"][tr]["ini"]; sh = max(sh, 16 * max(0, 1 - (t - t0) * 2.5) if t >= t0 else 0)
    rnd = random.Random(int(t * 1000))
    c.translate(W / 2 + rnd.uniform(-sh, sh), H / 2 + rnd.uniform(-sh, sh)); c.scale(z, z); c.translate(-W / 2, -H / 2)
    # ---- cenário
    CEN[cena.get("cenario", "cor_solida")](c, lt, **cena.get("opcoes", {}))
    # ---- objetos (atrás dos atores, a não ser que "frente": true)
    objs = cena.get("objetos", [])
    def desenhar_objs(frente):
        for o in objs:
            if bool(o.get("frente")) != frente: continue
            if "aparece_na_fala" in o and k < o["aparece_na_fala"]: continue
            x, y, s = o.get("x", 540), o.get("y", CHAO), o.get("s", 1.0)
            ent = o.get("aparece_na_fala"); tt0 = cena_info["falas"][ent]["ini"] if ent is not None and ent < len(cena_info["falas"]) else cena_info["ini"]
            a = o.get("anim", "")
            if "movimento" in o:
                m = o["movimento"]; kk = ease((t - tt0) / m.get("dur", d))
                x = lerp(m.get("de", [x, y])[0], m.get("ate", [x, y])[0], kk); y = lerp(m.get("de", [x, y])[1], m.get("ate", [x, y])[1], kk)
            if a == "flutuar": y += math.sin(t * 2.5) * 15
            if a == "pulsar": s *= 1 + .06 * math.sin(t * 6)
            if a == "pop" or ent is not None: s *= ease((t - tt0) / .25) * (1 + .15 * math.sin(clamp((t - tt0) / .25) * math.pi))
            if s <= 0.01: continue
            OBJ[o["nome"]](c, x, y, s, lt, **o.get("opcoes", {}))
    desenhar_objs(False)
    # ---- atores
    for a in cena.get("atores", []):
        if "aparece_na_fala" in a and k < a["aparece_na_fala"]: continue
        p = ctx["elenco"][a["quem"]]
        x, y, s = a.get("x", 540), a.get("y", CHAO), a.get("escala", 1.0)
        expr = _por_fala(a.get("expr"), k, "neutro"); br = _por_fala(a.get("bracos"), k, ("baixo", "baixo"), par=True)
        if isinstance(br, str): br = (br, br)
        pernas = _por_fala(a.get("pernas"), k, "em_pe"); olhar = _por_fala(a.get("olhar"), k, [0, 0], par=True)
        idade_extra = _por_fala(a.get("idade_extra"), k, 0.0)
        ent = a.get("aparece_na_fala"); tt0 = cena_info["falas"][ent]["ini"] if ent is not None else cena_info["ini"]
        if "movimento" in a:
            m = a["movimento"]; mk = clamp((t - tt0) / m.get("dur", d))
            x = lerp(m.get("de", x), m.get("ate", x), ease(mk) if not m.get("linear") else mk)
            if mk < 1 and m.get("andar", True): pernas = "andar" if pernas == "em_pe" else pernas
        entrada = a.get("entrada")
        ek = ease((t - tt0) / .35)
        if entrada == "esquerda": x = lerp(-300, x, ek)
        elif entrada == "direita": x = lerp(W + 300, x, ek)
        elif entrada == "baixo": y = lerp(H + 1100, y, ek)
        elif entrada == "pop": s *= ek * (1 + .12 * math.sin(clamp((t - tt0) / .35) * math.pi))
        rot = a.get("rot", 0); anim = _por_fala(a.get("anim"), k, "")
        if anim == "pular": y -= abs(math.sin(t * 7)) * 60
        elif anim == "tremer": x += math.sin(t * 60) * 6
        elif anim == "flutuar": y -= 40 + math.sin(t * 2.5) * 25
        elif anim == "girar": rot += t * 300 % 360
        elif anim == "sugado":    # entra no portal: gira e encolhe até o centro
            kk = ease(lt / d); rot += lt * 260 * (.3 + kk); s *= (1 - kk * .92); x = lerp(x, W / 2, kk); y = lerp(y, H * .45 + 500 * (1 - kk), kk)
        elif anim == "respirar": s *= 1 + .015 * math.sin(t * 2.2)
        if s <= .01: continue
        fala = 0.0
        if a.get("fala"): fala = float(ctx["env"][min(int(t * FPS), len(ctx["env"]) - 1)]) if any(f["ini"] <= t <= f["fim"] for f in cena_info["falas"]) else 0
        pg.desenhar(c, p, x, y, s, expr, tuple(br), pernas, fase=t * (9 if pernas != "correr" else 14), olhar=tuple(olhar), t=t, rot=rot,
                    fala=fala, suor=_por_fala(a.get("suor"), k, False) is True, espelhar=a.get("espelhar", False), idade_extra=idade_extra)
    desenhar_objs(True)
    # ---- título grande na tela (ex.: "ANO 1500")
    tit = cena.get("titulo")
    if tit:
        ent = tit.get("aparece_na_fala", 0)
        if k >= ent:
            tt0 = cena_info["falas"][ent]["ini"]; sc = ease((t - tt0) / .3) * (1 + .1 * math.sin(clamp((t - tt0) / .3) * math.pi))
            if sc > .01:
                c.save(); c.translate(W / 2, tit.get("y", 380)); c.scale(sc, sc)
                texto(c, tit["texto"], 0, 0, tit.get("tamanho", 170), tit.get("cor", AMARELO), 16); c.restore()
    c.restore()
    # ---- transição (flash/preto no começo; flash no fim se a próxima cena pedir)
    tr = cena.get("transicao", "corte")
    if tr == "flash" and lt < .35: c.drawRect(R(0, 0, W, H), P(C("#FFFFFF", int(255 * (1 - lt / .35)))))
    if tr == "preto" and lt < .5: c.drawRect(R(0, 0, W, H), P(C("#000000", int(255 * (1 - lt / .5)))))
    if ctx["prox_flash"].get(cena_info["i"]) and d - lt < .3: c.drawRect(R(0, 0, W, H), P(C("#FFFFFF", int(255 * (1 - (d - lt) / .3)))))
    # ---- selo "PARTE x/3" no canto + legenda
    if ctx["parte"]:
        f = fonte(44); sl = f"PARTE {ctx['parte']}/{ctx['total']}"; w = f.measureText(sl) + 36
        c.drawRoundRect(R(40, 90, 40 + w, 160), 18, 18, P(C("#000000", 140))); c.drawString(sl, 58, 143, f, P("#FFFFFF"))
    desenhar_legenda(c, t, ctx["blocos"], ctx.get("y_legenda", 1300))

# ============================================================ render paralelo por cena
_CTX = None
def _init(ctx): global _CTX; _CTX = ctx

def _render_cena(args):
    ci, pasta = args; ctx = _CTX; info = ctx["linha"][ci]
    f0, f1 = round(info["ini"] * FPS), round(info["fim"] * FPS)
    surf = skia.Surface(W, H); c = surf.getCanvas()
    tmp = os.path.join(pasta, f"cena_{ci:02d}.tmp.mp4"); final = os.path.join(pasta, f"cena_{ci:02d}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fr in range(f0, f1):
        desenhar_quadro(c, fr / FPS, info, ctx)
        ff.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    ff.stdin.close()
    if ff.wait() != 0: raise RuntimeError(f"ffmpeg falhou na cena {ci}")
    os.replace(tmp, final); return final

def _srt(blocos, caminho):
    def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f"{h:02d}:{m:02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    with open(caminho, "w", encoding="utf-8") as f:
        for i, b in enumerate(blocos, 1): f.write(f"{i}\n{ts(b['ini'])} --> {ts(b['fim'])}\n{' '.join(b['palavras'])}\n\n")

def renderizar(roteiro_path, audio_path, pasta, processos=None, progresso=None):
    t_inicio = time.time(); os.makedirs(pasta, exist_ok=True)
    rot = json.load(open(roteiro_path, encoding="utf-8")) if isinstance(roteiro_path, str) else roteiro_path
    idioma = rot.get("idioma", "pt")
    log = lambda m: (progresso or print)(m)
    log("lendo narração")
    voz = som.carregar(audio_path)
    falas = [f["texto"] for cena in rot["cenas"] for f in cena["falas"]]
    log("sincronizando falas com o áudio")
    tempos, metodo = som.alinhar(voz, falas, idioma=idioma, modelo=rot.get("modelo_whisper", "small"))
    dur_voz = len(voz) / som.SR; dur = max(dur_voz, tempos[-1][1]) + 1.2
    linha = montar_linha_do_tempo(rot, tempos, dur)
    blocos = blocos_legenda(linha, idioma)
    prox_flash = {i - 1: True for i, c in enumerate(linha) if i > 0 and c["cena"].get("transicao") == "flash"}
    ctx = {"linha": linha, "blocos": blocos, "elenco": elenco(rot.get("elenco")), "env": som.envelope(voz, FPS),
           "parte": rot.get("parte"), "total": rot.get("total", 3), "prox_flash": prox_flash, "y_legenda": rot.get("y_legenda", 1300)}
    # ---- vídeo (uma cena por processo)
    log(f"renderizando {len(linha)} cenas")
    with Pool(processos or max(1, min(len(linha), (os.cpu_count() or 2))), initializer=_init, initargs=(ctx,)) as pool:
        arquivos = pool.map(_render_cena, [(i, pasta) for i in range(len(linha))])
    lista = os.path.join(pasta, "lista.txt")
    open(lista, "w").write("".join(f"file '{os.path.abspath(a)}'\n" for a in arquivos))
    mudo = os.path.join(pasta, "mudo.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", mudo], check=True)
    # ---- áudio: whoosh nos cortes, efeitos pedidos no roteiro, música
    log("mixando trilha e efeitos")
    ev = []
    for i, c in enumerate(linha):
        cena = c["cena"]
        if i > 0: ev.append((c["ini"] - .3, "whoosh", .35))
        if cena.get("transicao") == "flash": ev += [(c["ini"] - 1.3, "riser", .4), (c["ini"], "boom", .8), (c["ini"], "brilho", 1.0)]
        for s in cena.get("sfx", []):
            nome, quando, g = (s, None, .6) if isinstance(s, str) else (s["nome"], s.get("na_fala"), s.get("volume", .6))
            t0 = c["ini"] if quando is None else c["falas"][min(quando, len(c["falas"]) - 1)]["ini"]
            ev.append((t0 + (s.get("atraso", 0) if isinstance(s, dict) else 0), nome, g))
    estereo = som.mixar(voz, dur, ev, rot.get("humor", "suspense"), rot.get("volume_musica", 1.0))
    wav = os.path.join(pasta, "trilha.wav"); sf.write(wav, estereo, som.SR)
    video = os.path.join(pasta, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", video], check=True)
    # ---- capa
    log("gerando capa")
    cp = rot.get("capa", {}); ci = min(cp.get("cena", 0), len(linha) - 1); info = linha[ci]
    tcapa = cp.get("tempo", info["ini"] + (info["fim"] - info["ini"]) * .6)
    ctx_capa = dict(ctx, blocos=[], parte=None)
    surf = skia.Surface(W, H); c = surf.getCanvas()
    capa(c, cp.get("frase", "MUNDO HIPOTÉTICO"), cp.get("amarelo", []), cp.get("vermelho", []), parte=rot.get("parte"), total=rot.get("total", 3),
         fundo=lambda cc: desenhar_quadro(cc, tcapa, info, ctx_capa), canal=cp.get("canal", "MUNDO HIPOTÉTICO" if idioma == "pt" else "WHAT IF WORLD"))
    surf.makeImageSnapshot().save(os.path.join(pasta, "capa.png"))
    _srt(blocos, os.path.join(pasta, "legenda.srt"))
    for a in arquivos + [lista, mudo, wav]: os.remove(a)
    rel = {"video": "video.mp4", "capa": "capa.png", "legenda": "legenda.srt", "duracao": round(dur, 2), "sincronia": metodo,
           "monetizavel": dur > MIN_DURACAO, "aviso": None if dur > MIN_DURACAO else f"Vídeo com {dur:.1f}s: precisa passar de {MIN_DURACAO:.0f}s para monetizar.",
           "falas": [{"texto": f, "ini": round(a, 2), "fim": round(b, 2)} for f, (a, b) in zip(falas, tempos)],
           "tempo_render_s": round(time.time() - t_inicio, 1)}
    json.dump(rel, open(os.path.join(pasta, "relatorio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("pronto"); return rel

if __name__ == "__main__":
    print(json.dumps(renderizar(sys.argv[1], sys.argv[2], sys.argv[3]), ensure_ascii=False, indent=1))
