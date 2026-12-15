# Gerador de personagens 2D (estilo flat "explicativo")
# Uso:  p = Personagem(pele=PELES[2], cabelo="tigela", ...)  ou  p = aleatorio(seed=42)
#       desenhar(c, p, x, y, s=1.0, expr="feliz", bracos=("baixo","apontar"), pernas="andar", fase=t*8, t=t, fala=0.6)
import math, random
from dataclasses import dataclass, field, replace
import skia
from .base import C, P, R, mix, escuro, claro, clamp, caminho

PELES = ["#F3D3B5", "#E9B68D", "#D49A6A", "#B97A4B", "#8D5A3B", "#5E3B26"]
CORES_CABELO = ["#1E1612", "#3B2A1E", "#6B3A1E", "#A8642A", "#D9A441", "#E8D08A", "#B5B5B5", "#B03A2E"]
CORES_ROUPA = ["#2E3442", "#C0392B", "#2471A3", "#1E8449", "#7D3C98", "#D68910", "#F4F6F7", "#17202A", "#E91E63", "#16A085", "#5D6D7E", "#F1C40F"]
CORES_CALCA = ["#8C9099", "#2C3E50", "#1F3A5F", "#5D4037", "#17202A", "#7F8C8D", "#3E5641"]

CABELOS_M = ["tigela", "curto", "espetado", "topete", "careca", "black", "cacheado", "moicano"]
CABELOS_F = ["longo", "rabo", "coque", "black", "cacheado", "chanel", "tranca"]
ROUPAS = ["camiseta", "camisa", "terno", "vestido", "jaleco", "moletom", "regata", "astronauta", "uniforme", "colete"]
EXPRESSOES = ["neutro", "feliz", "rindo", "triste", "chorando", "bravo", "surpreso", "chocado", "preocupado",
              "pensando", "olhos_fechados", "sono", "convencido", "assustado", "envergonhado", "apaixonado", "tonto"]
BRACOS = ["baixo", "fora", "alto", "apontar", "queixo", "cintura", "choque", "cabeca", "rosto", "aceno",
          "segurar", "cruzado", "comemorar", "correr", "boca", "dar_de_ombros", "ombro"]
PERNAS = ["em_pe", "andar", "correr", "sentado", "pular", "aberto"]

@dataclass
class Personagem:
    pele: str = "#D49A6A"
    cabelo: str = "tigela"
    cor_cabelo: str = "#1E1612"
    roupa: str = "camiseta"
    cor_roupa: str = "#2E3442"
    cor_roupa2: str = "#F4F6F7"      # cor secundária (camisa por baixo do terno/jaleco, gravata etc.)
    parte_baixo: str = "bermuda"     # bermuda | calca | saia
    cor_calca: str = "#8C9099"
    sapato: str = "chinelo"          # chinelo | tenis | sapato | bota
    cor_sapato: str = "#2F6FB3"
    idade: str = "adulto"            # crianca | adulto | idoso
    corpo: str = "normal"            # normal | magro | forte | gordo
    barba: str = ""                  # "" | barba | bigode | cavanhaque
    acessorios: tuple = ()           # oculos, oculos_sol, bone, chapeu, coroa, capacete, fone, capacete_obra, gravata_borboleta, brinco, cachecol
    feminino: bool = False
    nome: str = ""

def aleatorio(seed=None, feminino=None, idade=None, **forcar):
    """Cria um personagem aleatório coerente. Qualquer campo pode ser forçado: aleatorio(3, roupa='terno')"""
    r = random.Random(seed)
    fem = r.random() < 0.5 if feminino is None else feminino
    idade = idade or r.choices(["crianca", "adulto", "idoso"], [2, 7, 1.5])[0]
    cab = r.choice(CABELOS_F if fem else CABELOS_M)
    cor_cab = r.choice(CORES_CABELO[:6]) if idade != "idoso" else r.choice(["#B5B5B5", "#D5D5D5", "#9A9A9A"])
    if idade == "idoso" and not fem and r.random() < .5: cab = "careca"
    roupa = r.choices(ROUPAS, [5, 3, 2, 3 if fem else 0, 1, 3, 1, 0.3, 0.6, 1])[0]
    baixo = "saia" if fem and r.random() < .3 else r.choice(["bermuda", "calca", "calca"])
    if idade == "idoso" or roupa in ("terno", "uniforme", "jaleco"): baixo = "calca" if baixo == "bermuda" else baixo
    sap = "chinelo" if baixo == "bermuda" and r.random() < .5 else r.choice(["tenis", "sapato", "tenis"])
    if roupa == "terno": sap = "sapato"
    acc = []
    if r.random() < .25: acc.append(r.choice(["oculos", "oculos", "oculos_sol"]))
    if r.random() < .12: acc.append(r.choice(["bone", "chapeu", "fone"]))
    if fem and r.random() < .3: acc.append("brinco")
    p = Personagem(pele=r.choice(PELES), cabelo=cab, cor_cabelo=cor_cab, roupa=roupa, cor_roupa=r.choice(CORES_ROUPA),
                   cor_roupa2=r.choice(["#F4F6F7", "#D6EAF8", "#FADBD8"]), parte_baixo=baixo, cor_calca=r.choice(CORES_CALCA),
                   sapato=sap, cor_sapato=r.choice(["#2F6FB3", "#C0392B", "#17202A", "#F4F6F7", "#6E2C00"]), idade=idade,
                   corpo=r.choices(["normal", "magro", "forte", "gordo"], [6, 2, 1.5, 1.5])[0],
                   barba=(r.choice(["", "", "barba", "bigode", "cavanhaque"]) if not fem and idade != "crianca" else ""),
                   acessorios=tuple(acc), feminino=fem)
    return replace(p, **forcar)

# ---------------------------------------------------------------- geometria
def _medidas(p):
    L, T = {"crianca": (.6, .68), "adulto": (1, 1), "idoso": (.95, .95)}[p.idade]
    Wf = {"normal": 1, "magro": .85, "forte": 1.15, "gordo": 1.3}[p.corpo]
    if p.idade == "crianca": Wf *= .85
    m = {"L": L, "T": T, "Wf": Wf}
    m["quadril"] = -175 * L
    m["cintura"] = m["quadril"] - 175 * T
    m["ombro"] = m["cintura"] - 290 * T
    m["cab"] = m["ombro"] - 205
    m["sw"] = 112 * Wf            # meia largura dos ombros
    m["hw"] = 100 * Wf            # meia largura do quadril
    m["braco1"], m["braco2"] = 150 * T, 140 * T
    return m

def _ik(sx, sy, hx, hy, l1, l2, lado):
    """cotovelo para uma mão em (hx,hy) — dobra para fora/baixo"""
    dx, dy = hx - sx, hy - sy; d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1))
    a = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    base = math.atan2(dy, dx); ang = base - lado * a
    ex, ey = sx + math.cos(ang) * l1, sy + math.sin(ang) * l1
    # se a mão chegou "longe demais", reposiciona na direção certa
    return ex, ey, sx + dx / math.hypot(dx, dy) * min(math.hypot(dx, dy), l1 + l2 - 1) if math.hypot(dx, dy) else hx, \
        sy + dy / math.hypot(dx, dy) * min(math.hypot(dx, dy), l1 + l2 - 1) if math.hypot(dx, dy) else hy

def _alvo_mao(pose, lado, m, t, fase):
    """posição da mão (coordenadas do corpo). lado = -1 esquerda da tela, +1 direita"""
    sx, sy, cab = lado * m["sw"], m["ombro"] + 12, m["cab"]
    o = lambda dx, dy: (sx + lado * dx, sy + dy)          # relativo ao ombro, dx "para fora"
    k = m["T"]
    if pose == "baixo":     return o(14, 282 * k)
    if pose == "fora":      return o(150 * k, 200 * k)
    if pose == "alto":      return o(40, -285 * k)
    if pose == "apontar":   return o(275 * k, -70 * k)
    if pose == "queixo":    return (lado * 25, cab + 135)
    if pose == "cintura":   return o(25, 190 * k)
    if pose == "choque":    return o(120 * k, -170 * k)
    if pose == "cabeca":    return (lado * 118, cab - 70)
    if pose == "rosto":     return (lado * 5, cab + 30)
    if pose == "boca":      return (lado * 6, cab + 80)
    if pose == "aceno":     return o(150 * k + math.sin(t * 12) * 30, -220 * k)
    if pose == "segurar":   return (lado * 70, sy + 190 * k)
    if pose == "cruzado":   return (-lado * 95, sy + 150 * k)
    if pose == "comemorar": return o(165 * k, -250 * k)
    if pose == "correr":    return o(40 + math.sin(fase + (lado > 0) * math.pi) * 80 * k, 230 * k)
    if pose == "dar_de_ombros": return o(165 * k, 40 * k)
    if pose == "ombro":     return (-lado * 70, sy + 20)   # mão no ombro oposto (frio, vergonha)
    return o(14, 282 * k)

# ---------------------------------------------------------------- partes
def _cabelo_tras(c, p, hy, cor):
    st = p.cabelo
    if st == "longo":
        c.drawRoundRect(R(-178, hy - 120, 178, hy + 230), 90, 90, P(cor))
    elif st == "chanel":
        c.drawRoundRect(R(-175, hy - 120, 175, hy + 110), 70, 70, P(cor))
    elif st == "tranca":
        c.drawRoundRect(R(-170, hy - 120, 170, hy + 60), 70, 70, P(cor))
        for i in range(5): c.drawOval(R(120, hy + 30 + i * 52, 182, hy + 92 + i * 52), P(cor))
    elif st == "rabo":
        pa = skia.Path(); pa.moveTo(120, hy - 110); pa.quadTo(250, hy - 60, 215, hy + 170); pa.quadTo(150, hy + 40, 110, hy - 40); pa.close()
        c.drawPath(pa, P(cor))
    elif st == "coque":
        c.drawCircle(0, hy - 168, 66, P(cor))
    elif st == "black":
        c.drawCircle(0, hy - 45, 205, P(cor))
    elif st == "cacheado":
        for i in range(11):
            a = math.pi * (0.95 + i * 0.11); c.drawCircle(math.cos(a) * 160, hy - 20 + math.sin(a) * 160, 58, P(cor))

def _cabelo_frente(c, p, hy, cor):
    st = p.cabelo
    clip = skia.Path(); clip.addCircle(0, hy - 4, 160)
    c.save(); c.clipPath(clip, doAntiAlias=True)
    pa = skia.Path()
    if st == "tigela":
        pa.moveTo(-175, hy + 30); pa.lineTo(-150, hy + 30); pa.quadTo(-148, hy - 70, -80, hy - 78)
        pa.quadTo(-20, hy - 60, 20, hy - 82); pa.quadTo(110, hy - 70, 150, hy + 30); pa.lineTo(175, hy + 30)
        pa.lineTo(175, hy - 200); pa.lineTo(-175, hy - 200); pa.close()
    elif st in ("curto", "espetado", "topete", "moicano"):
        pa.moveTo(-175, hy - 20); pa.lineTo(-148, hy - 20); pa.quadTo(-140, hy - 90, -60, hy - 100)
        pa.quadTo(0, hy - 92, 70, hy - 102); pa.quadTo(140, hy - 90, 148, hy - 20); pa.lineTo(175, hy - 20)
        pa.lineTo(175, hy - 200); pa.lineTo(-175, hy - 200); pa.close()
        if st == "moicano": pa = skia.Path()
    elif st in ("longo", "chanel", "tranca"):
        pa.moveTo(-175, hy + 60); pa.lineTo(-150, hy + 60); pa.quadTo(-150, hy - 40, -60, hy - 80)
        pa.quadTo(40, hy - 120, 90, hy - 60); pa.quadTo(130, hy - 20, 150, hy + 60); pa.lineTo(175, hy + 60)
        pa.lineTo(175, hy - 200); pa.lineTo(-175, hy - 200); pa.close()
    elif st in ("rabo", "coque"):
        pa.moveTo(-175, hy - 10); pa.lineTo(-150, hy - 10); pa.quadTo(-130, hy - 95, 0, hy - 100)
        pa.quadTo(130, hy - 95, 150, hy - 10); pa.lineTo(175, hy - 10); pa.lineTo(175, hy - 200); pa.lineTo(-175, hy - 200); pa.close()
    elif st in ("black", "cacheado"):
        pa.moveTo(-175, hy - 30); pa.lineTo(-150, hy - 30); pa.quadTo(-120, hy - 85, 0, hy - 85)
        pa.quadTo(120, hy - 85, 150, hy - 30); pa.lineTo(175, hy - 30); pa.lineTo(175, hy - 200); pa.lineTo(-175, hy - 200); pa.close()
    elif st == "careca":
        if p.idade == "idoso":
            for lado in (-1, 1): c.drawOval(R(lado * 160 - 25, hy - 40, lado * 160 + 25, hy + 30), P(cor))
    c.drawPath(pa, P(cor)); c.restore()
    if st == "espetado":
        for i in range(6):
            x = -110 + i * 44; c.drawPath(caminho([(x - 34, hy - 120), (x + 6, hy - 200 + (i % 2) * 22), (x + 36, hy - 118)]), P(cor))
    if st == "topete":
        c.drawOval(R(-110, hy - 190, 60, hy - 100), P(cor))
    if st == "moicano":
        c.drawRoundRect(R(-30, hy - 215, 30, hy - 90), 28, 28, P(cor))
    if st == "cacheado":
        for i in range(7): c.drawCircle(-120 + i * 40, hy - 105 + (i % 2) * 10, 34, P(cor))

def _rosto(c, p, hy, expr, olhar, t, piscar, fala, cor_cab):
    fy = hy + 10
    bl = 1.0
    if piscar and expr not in ("olhos_fechados", "rindo", "sono", "tonto"):
        if (t + (hash(p.nome) % 7) * 0.37) % 3.4 < 0.12: bl = 0.12
    grande = expr in ("surpreso", "chocado", "assustado")
    er = 25 if grande else 22
    tinta = "#151515"
    for lado in (-1, 1):
        ex, ey = lado * 50, fy
        if expr in ("olhos_fechados",):
            c.drawArc(R(ex - 22, ey - 18, ex + 22, ey + 16), 20, 140, False, P(tinta, 6))
        elif expr == "rindo":
            c.drawArc(R(ex - 22, ey - 10, ex + 22, ey + 26), 200, 140, False, P(tinta, 7))
        elif expr == "tonto":
            pa = skia.Path(); pa.moveTo(ex, ey)
            for i in range(1, 30): a = i * .5; r = i * .8; pa.lineTo(ex + math.cos(a + t * 6) * r, ey + math.sin(a + t * 6) * r)
            c.drawPath(pa, P(tinta, 4))
        elif expr == "apaixonado":
            hp = skia.Path(); hp.moveTo(ex, ey + 18); hp.cubicTo(ex - 34, ey - 6, ex - 14, ey - 30, ex, ey - 12)
            hp.cubicTo(ex + 14, ey - 30, ex + 34, ey - 6, ex, ey + 18); c.drawPath(hp, P("#E74C3C"))
        else:
            c.drawOval(R(ex - er, ey - er * bl, ex + er, ey + er * bl), P("#FFFFFF"))
            pr = 7 if expr in ("chocado", "assustado") else 12
            c.drawOval(R(ex + olhar[0] * 8 - pr, ey + olhar[1] * 8 - pr * bl, ex + olhar[0] * 8 + pr, ey + olhar[1] * 8 + pr * bl), P(tinta))
            if expr == "sono":
                c.drawRect(R(ex - 27, ey - 27, ex + 27, ey + 2), P(p.pele)); c.drawLine(ex - 24, ey + 1, ex + 24, ey + 1, P(tinta, 5))
            if expr == "bravo":
                c.drawPath(caminho([(ex - 30, ey - 30), (ex + 30, ey - 30), (ex + 30 * -lado, ey - 6)]), P(p.pele))
        if p.feminino and expr not in ("olhos_fechados", "rindo", "apaixonado", "tonto"):
            ox = ex + lado * 20
            c.drawLine(ox, ey - 16, ox + lado * 12, ey - 26, P(tinta, 4)); c.drawLine(ox - lado * 6, ey - 21, ox + lado * 2, ey - 33, P(tinta, 4))
    # sobrancelhas: (subida, inclinação)
    sb = {"neutro": (0, 0), "feliz": (-6, 0), "rindo": (-8, 0), "triste": (-4, 16), "chorando": (-4, 18), "bravo": (6, -18),
          "surpreso": (-18, 0), "chocado": (-28, 0), "preocupado": (-6, 14), "pensando": (-4, 0), "olhos_fechados": (0, 0),
          "sono": (4, 0), "convencido": (0, -6), "assustado": (-24, 12), "envergonhado": (-4, 10), "apaixonado": (-8, 0), "tonto": (-6, 6)}.get(expr, (0, 0))
    by = fy - 50; cs = escuro(cor_cab, .3)
    for lado in (-1, 1):
        sobe = sb[0] - (12 if (expr in ("pensando", "convencido") and lado == 1) else 0)
        c.drawLine(lado * 28, by + sobe - sb[1] * .5, lado * 72, by + sobe + sb[1] * .5, P(cs, 9 if p.feminino else 10) if not p.feminino else P(cs, 7))
    # boca
    my = fy + 62; tinta_b = "#2A1A14"; lab = "#B03A48" if p.feminino else None
    if fala > 0.02 and expr in ("neutro", "feliz", "preocupado", "pensando", "convencido", "bravo", "triste"):
        h = 6 + 30 * fala
        c.drawOval(R(-26, my - 6, 26, my - 6 + h), P("#5A1E1E"))
        if h > 18: c.drawOval(R(-14, my - 6 + h * .55, 14, my - 6 + h), P("#E0606A"))
    elif expr in ("neutro", "olhos_fechados", "sono"):
        c.drawArc(R(-34, my - 26, 34, my + 10), 25, 130, False, P(lab or tinta_b, 6))
    elif expr in ("feliz", "rindo", "apaixonado"):
        w = 46 if expr == "rindo" else 40
        mp = skia.Path(); mp.moveTo(-w, my - 8); mp.quadTo(0, my + (64 if expr == "rindo" else 52), w, my - 8); mp.close()
        c.drawPath(mp, P("#5A1E1E")); c.drawOval(R(-16, my + 8, 16, my + 26), P("#E0606A"))
        c.drawRect(R(-w * .7, my - 8, w * .7, my), P("#FFFFFF"))
    elif expr in ("triste", "chorando"):
        c.drawArc(R(-30, my, 30, my + 36), 200, 140, False, P(tinta_b, 6))
    elif expr == "surpreso":
        c.drawOval(R(-13, my - 6, 13, my + 22), P("#4A1A1A"))
    elif expr in ("chocado", "assustado"):
        c.drawOval(R(-24, my - 12, 24, my + 40), P("#4A1A1A"))
        if expr == "assustado": c.drawRect(R(-18, my - 8, 18, my + 2), P("#FFFFFF"))
    elif expr in ("preocupado", "envergonhado"):
        wp = skia.Path(); wp.moveTo(-30, my + 8); wp.quadTo(-15, my - 4, 0, my + 6); wp.quadTo(15, my + 16, 30, my + 4)
        c.drawPath(wp, P(tinta_b, 6))
    elif expr == "bravo":
        c.drawLine(-28, my + 8, 28, my + 8, P(tinta_b, 7))
    elif expr in ("pensando", "convencido"):
        c.drawLine(-12, my + 8, 28, my - 4, P(tinta_b, 6))
    elif expr == "tonto":
        wp = skia.Path(); wp.moveTo(-30, my)
        for i in range(1, 7): wp.lineTo(-30 + i * 10, my + (8 if i % 2 else -2))
        c.drawPath(wp, P(tinta_b, 5))
    # extras
    if expr in ("envergonhado", "apaixonado"):
        for lado in (-1, 1): c.drawOval(R(lado * 88 - 28, fy + 22, lado * 88 + 28, fy + 44), P(C("#FF6F7A", 140)))
    if expr == "chorando":
        for lado in (-1, 1):
            k = (t * 1.5) % 1
            c.drawRoundRect(R(lado * 52 - 9, fy + 18, lado * 52 + 9, fy + 40 + 90 * k), 9, 9, P(C("#7FC8F8", 220)))
    if expr == "bravo":
        c.drawPath(caminho([(105, hy - 95), (120, hy - 80), (135, hy - 95), (120, hy - 110)], True), P("#E74C3C", 6))
    if expr == "tonto":
        for i in range(3):
            a = t * 4 + i * 2.1; x, y = math.cos(a) * 130, hy - 175 + math.sin(a) * 25
            _estrela(c, x, y, 18, "#F4D03F")
    if expr == "sono":
        f = skia.Font(None, 50); c.drawString("Z", 150, hy - 140 - (t * 30) % 40, f, P("#FFFFFF"))
    return my

def _estrela(c, x, y, r, cor):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    c.drawPath(caminho(pts), P(cor))

def _barba(c, p, hy, cor):
    fy = hy + 10; my = fy + 62
    clip = skia.Path(); clip.addCircle(0, hy, 152); c.save(); c.clipPath(clip, doAntiAlias=True)
    if p.barba == "barba":
        pa = skia.Path(); pa.moveTo(-152, fy); pa.quadTo(-120, my - 18, -40, my - 14); pa.quadTo(0, my - 26, 40, my - 14)
        pa.quadTo(120, my - 18, 152, fy); pa.lineTo(152, hy + 200); pa.lineTo(-152, hy + 200); pa.close()
        c.drawPath(pa, P(cor)); c.drawOval(R(-30, my - 6, 30, my + 18), P(p.pele))
    c.restore()
    if p.barba == "bigode":
        pa = skia.Path(); pa.moveTo(-50, my); pa.quadTo(-25, my - 30, 0, my - 14); pa.quadTo(25, my - 30, 50, my); pa.quadTo(0, my - 8, -50, my)
        c.drawPath(pa, P(cor))
    if p.barba == "cavanhaque":
        c.drawOval(R(-28, my + 22, 28, my + 70), P(cor))

def _acessorios(c, p, hy, cor_cab):
    fy = hy + 10
    for a in p.acessorios:
        if a == "oculos":
            for lado in (-1, 1): c.drawCircle(lado * 50, fy, 36, P("#1C1C1C", 7))
            c.drawLine(-14, fy, 14, fy, P("#1C1C1C", 6))
        elif a == "oculos_sol":
            for lado in (-1, 1): c.drawRoundRect(R(lado * 50 - 40, fy - 26, lado * 50 + 40, fy + 26), 18, 18, P("#111111"))
            c.drawLine(-12, fy - 8, 12, fy - 8, P("#111111", 7))
            c.drawLine(-70, fy - 14, -50, fy - 2, P(C("#FFFFFF", 120), 5))
        elif a == "bone":
            c.drawArc(R(-158, hy - 170, 158, hy + 30), 180, 180, True, P(p.cor_roupa))
            c.drawRoundRect(R(-20, hy - 84, 210, hy - 58), 13, 13, P(escuro(p.cor_roupa, .2)))
            c.drawCircle(0, hy - 168, 10, P(escuro(p.cor_roupa, .3)))
        elif a == "chapeu":
            c.drawOval(R(-215, hy - 110, 215, hy - 60), P("#4E342E"))
            c.drawRoundRect(R(-120, hy - 230, 120, hy - 80), 40, 40, P("#5D4037"))
            c.drawRect(R(-120, hy - 125, 120, hy - 100), P("#212121"))
        elif a == "coroa":
            c.drawPath(caminho([(-110, hy - 120), (-110, hy - 220), (-55, hy - 165), (0, hy - 240), (55, hy - 165), (110, hy - 220), (110, hy - 120)]), P("#F4C430"))
            for x in (-55, 0, 55): c.drawCircle(x, hy - 140, 12, P("#E74C3C"))
        elif a == "capacete":
            c.drawCircle(0, hy, 205, P(C("#D6EAF8", 70))); c.drawCircle(0, hy, 205, P("#ECF0F1", 14))
            c.drawArc(R(-170, hy - 170, 170, hy + 170), 210, 50, False, P(C("#FFFFFF", 200), 12))
        elif a == "capacete_obra":
            c.drawArc(R(-160, hy - 190, 160, hy + 10), 180, 180, True, P("#F4D03F"))
            c.drawRoundRect(R(-185, hy - 100, 185, hy - 76), 12, 12, P("#D4AC0D"))
        elif a == "fone":
            c.drawArc(R(-170, hy - 190, 170, hy + 60), 190, 160, False, P("#212121", 20))
            for lado in (-1, 1): c.drawRoundRect(R(lado * 165 - 30, hy - 30, lado * 165 + 30, hy + 60), 20, 20, P("#C0392B"))
        elif a == "brinco":
            for lado in (-1, 1): c.drawCircle(lado * 152, hy + 50, 11, P("#F4C430"))
        elif a == "gravata_borboleta":
            pass  # desenhada no tronco
        elif a == "cachecol":
            pass

def _sapato(c, p, x, y):
    s, cor = p.sapato, p.cor_sapato
    if s == "chinelo":
        c.drawOval(R(x - 42, y - 22, x + 42, y + 2), P(cor)); c.drawOval(R(x - 26, y - 32, x + 26, y - 10), P(p.pele))
    elif s == "tenis":
        c.drawRoundRect(R(x - 44, y - 40, x + 44, y + 2), 20, 20, P(cor if cor != "#F4F6F7" else "#FFFFFF"))
        c.drawRect(R(x - 44, y - 8, x + 44, y + 2), P("#ECF0F1")); c.drawLine(x - 14, y - 30, x + 14, y - 30, P("#FFFFFF", 4))
    elif s == "bota":
        c.drawRoundRect(R(x - 36, y - 90, x + 40, y + 2), 14, 14, P("#5D4037"))
    else:
        c.drawRoundRect(R(x - 42, y - 32, x + 42, y + 2), 16, 16, P("#1B1B1B"))

# ---------------------------------------------------------------- personagem completo
def desenhar(c, p, x, y, s=1.0, expr="neutro", bracos=("baixo", "baixo"), pernas="em_pe", fase=0.0, olhar=(0, 0),
             t=0.0, rot=0.0, fala=0.0, piscar=True, suor=False, espelhar=False, idade_extra=0.0, sombra=True):
    """Desenha o personagem com os pés em (x,y). s = escala (1 ≈ 1000 px de altura para adulto)."""
    m = _medidas(p)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(-s if espelhar else s, s)
    pele, pele_e = p.pele, escuro(p.pele, .12)
    cor_cab = mix(p.cor_cabelo, "#C8C8C8", idade_extra)
    if sombra and pernas != "pular": c.drawOval(R(-140 * m["Wf"], -22, 140 * m["Wf"], 18), P(C("#000000", 45)))
    yq, yc, yo, hy = m["quadril"], m["cintura"], m["ombro"], m["cab"]
    if pernas == "pular": c.translate(0, -80)

    # ---- cabelo de trás
    _cabelo_tras(c, p, hy, cor_cab)

    # ---- pernas (cada perna: quadril -> joelho -> pé)
    pernas_pts = []
    for lado in (-1, 1):
        hx = lado * 48 * m["Wf"]
        if pernas == "andar":
            sw = math.sin(fase + (lado > 0) * math.pi) * 34
            pts = [(hx, yq), (hx + sw * .5, yq * .5), (hx + sw, -28)]
        elif pernas == "correr":
            sw = math.sin(fase + (lado > 0) * math.pi)
            pts = [(hx, yq), (hx + sw * 60, yq * .5 - max(0, sw) * 30), (hx + sw * 45 - max(0, sw) * 20, -28 - max(0, sw) * 70)]
        elif pernas == "sentado":
            pts = [(hx, yq), (hx + lado * 6 + 40, yq + 10), (hx + lado * 6 + 40, -28)]
        elif pernas == "pular":
            pts = [(hx, yq), (hx + lado * 30, yq * .45), (hx + lado * 10, -60)]
        elif pernas == "aberto":
            pts = [(hx, yq), (hx + lado * 40, yq * .5), (hx + lado * 80, -28)]
        else:
            pts = [(hx, yq), (hx, yq * .5), (hx, -28)]
        pernas_pts.append(pts)
        c.drawLine(*pts[0], *pts[1], P(pele, 32 * min(1.1, m["Wf"]))); c.drawLine(*pts[1], *pts[2], P(pele, 32 * min(1.1, m["Wf"])))
        _sapato(c, p, pts[2][0], pts[2][1] + 28)

    # ---- parte de baixo da roupa
    cb = p.cor_calca
    sem_baixo = p.roupa == "vestido"
    if p.roupa == "astronauta": cb = "#ECF0F1"
    if not sem_baixo:
        for pts in pernas_pts:
            if p.parte_baixo == "calca" or p.roupa == "astronauta":
                c.drawLine(*pts[0], *pts[1], P(cb, 56 * m["Wf"])); c.drawLine(pts[1][0], pts[1][1], pts[2][0] + (pts[2][0] - pts[1][0]) * -.12, pts[2][1] - 18, P(cb, 50 * m["Wf"]))
            elif p.parte_baixo == "bermuda":
                kx, ky = pts[0][0] + (pts[1][0] - pts[0][0]) * 1.05, pts[0][1] + (pts[1][1] - pts[0][1]) * 1.05
                c.drawLine(pts[0][0], pts[0][1] - 10, kx, ky, P(cb, 64 * m["Wf"], redondo=False))
                c.drawLine(kx - (kx - pts[0][0]) * .12, ky - (ky - pts[0][1]) * .12, kx, ky, P(escuro(cb, .15), 64 * m["Wf"], redondo=False))
        if p.parte_baixo == "saia" and p.roupa != "astronauta":
            c.drawPath(caminho([(-m["hw"], yc), (m["hw"], yc), (m["hw"] * 1.35, yq + 70), (-m["hw"] * 1.35, yq + 70)]), P(cb))
        else:
            c.drawRoundRect(R(-m["hw"], yc - 4, m["hw"], yq + 12), 16, 16, P(cb))
    # ---- tronco
    sw, hw = m["sw"], m["hw"]
    roupa = p.cor_roupa if p.roupa != "astronauta" else "#ECF0F1"
    tr = skia.Path()
    barriga = 30 * (m["Wf"] - 1) * 3 if p.corpo == "gordo" else 0
    tr.moveTo(-sw + 45, yo - 25); tr.quadTo(-sw - 6, yo - 22, -sw - 8, yo + 20)
    tr.quadTo(-hw - 8 - barriga, (yo + yc) / 2 + 40, -hw + 2, yc + 15)
    tr.lineTo(hw - 2, yc + 15); tr.quadTo(hw + 8 + barriga, (yo + yc) / 2 + 40, sw + 8, yo + 20)
    tr.quadTo(sw + 6, yo - 22, sw - 45, yo - 25); tr.quadTo(0, yo, -sw + 45, yo - 25); tr.close()
    if p.roupa == "vestido":   # vestido vai até o joelho
        c.drawPath(caminho([(-hw, yc - 40), (hw, yc - 40), (hw * 1.45, yq * .45), (-hw * 1.45, yq * .45)]), P(roupa))
    c.drawPath(tr, P(roupa)); c.drawPath(tr, P(escuro(roupa, .25), 3))
    c.drawRect(R(-24, yo - 60, 24, yo - 12), P(pele_e))                 # pescoço
    cx0 = 0
    if p.roupa == "camisa" or p.roupa == "uniforme":
        for lado in (-1, 1): c.drawPath(caminho([(0, yo - 4), (lado * 52, yo - 30), (lado * 40, yo + 34)]), P(claro(roupa, .25)))
        for i in range(4): c.drawCircle(0, yo + 50 + i * 60 * m["T"], 6, P(escuro(roupa, .35)))
        if p.roupa == "uniforme":
            _estrela(c, -60 * m["Wf"], yo + 70, 22, "#F4C430"); c.drawRect(R(-hw, yc - 30, hw, yc), P("#1B1B1B"))
    elif p.roupa == "terno" or p.roupa == "colete":
        c.drawPath(caminho([(-45, yo - 22), (45, yo - 22), (0, yo + 150 * m["T"])]), P(p.cor_roupa2))
        c.drawPath(caminho([(-12, yo - 10), (12, yo - 10), (16, yo + 130 * m["T"]), (0, yo + 160 * m["T"]), (-16, yo + 130 * m["T"])]), P("#C0392B"))
        for lado in (-1, 1): c.drawPath(caminho([(lado * 45, yo - 22), (lado * 20, yo + 150 * m["T"]), (lado * 70, yo + 40)]), P(escuro(roupa, .25)))
        c.drawCircle(0, yo + 200 * m["T"], 7, P(escuro(roupa, .4)))
    elif p.roupa == "jaleco":
        c.drawPath(caminho([(-40, yo - 20), (40, yo - 20), (30, yc + 10), (-30, yc + 10)]), P(p.cor_roupa2 if p.cor_roupa2 != "#F4F6F7" else "#5DADE2"))
        for lado in (-1, 1):
            c.drawPath(caminho([(lado * 40, yo - 24), (lado * (sw + 8), yo + 10), (lado * (hw + 25), yq + 40), (lado * 22, yq + 40), (lado * 22, yo + 120)]), P("#FDFEFE"))
            c.drawPath(caminho([(lado * 40, yo - 24), (lado * (sw + 8), yo + 10), (lado * (hw + 25), yq + 40), (lado * 22, yq + 40), (lado * 22, yo + 120)]), P("#BFC9CA", 3))
        c.drawRect(R(-sw * .6 - 20, yo + 90, -sw * .6 + 20, yo + 130), P("#2E86C1"))
    elif p.roupa == "moletom":
        c.drawOval(R(-80, yo - 50, 80, yo + 10), P(escuro(roupa, .18)))
        c.drawRoundRect(R(-70, yc - 120 * m["T"], 70, yc - 20), 20, 20, P(escuro(roupa, .1)))
        for lado in (-1, 1): c.drawLine(lado * 22, yo - 8, lado * 26, yo + 80, P("#ECF0F1", 5))
    elif p.roupa == "astronauta":
        c.drawRoundRect(R(-60, yo + 50, 60, yo + 150), 14, 14, P("#5D6D7E"))
        for i, col in enumerate(("#E74C3C", "#F4D03F", "#2ECC71")): c.drawCircle(-30 + i * 30, yo + 100, 10, P(col))
        c.drawRect(R(-hw, yc - 25, hw, yc + 5), P("#5D6D7E"))
    elif p.roupa == "colete":
        pass
    if "gravata_borboleta" in p.acessorios:
        c.drawPath(caminho([(0, yo - 6), (-34, yo - 24), (-34, yo + 12)]), P("#C0392B")); c.drawPath(caminho([(0, yo - 6), (34, yo - 24), (34, yo + 12)]), P("#C0392B"))
    if "cachecol" in p.acessorios:
        c.drawRoundRect(R(-70, yo - 40, 70, yo + 6), 20, 20, P("#C0392B")); c.drawRect(R(20, yo - 10, 60, yo + 120), P("#A93226"))

    # ---- cabeça
    for lado in (-1, 1): c.drawCircle(lado * 150, hy + 15, 26, P(pele))
    c.drawCircle(0, hy, 152, P(pele))
    c.save(); hc = skia.Path(); hc.addCircle(0, hy, 152); c.clipPath(hc, doAntiAlias=True)
    sp = skia.Path(); sp.addCircle(0, hy, 160); sp.addCircle(-26, hy - 10, 150); sp.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(sp, P(pele_e, alpha=.35)); c.restore()
    if p.idade == "idoso" or idade_extra > .4:
        a = 255 if p.idade == "idoso" else int(255 * clamp((idade_extra - .4) * 2))
        for lado in (-1, 1):
            c.drawLine(lado * 82, hy + 12, lado * 98, hy + 22, P(C(escuro(pele, .25), a), 4))
            c.drawLine(lado * 82, hy + 28, lado * 96, hy + 34, P(C(escuro(pele, .25), a), 4))
        c.drawLine(-40, hy - 72, 40, hy - 72, P(C(escuro(pele, .2), a), 4))
    _cabelo_frente(c, p, hy, cor_cab)
    _rosto(c, p, hy, expr, olhar, t, piscar, fala, cor_cab)
    if p.barba: _barba(c, p, hy, cor_cab)
    _acessorios(c, p, hy, cor_cab)
    if suor:
        d = skia.Path(); d.moveTo(128, hy - 60); d.quadTo(112, hy - 22, 128, hy - 14); d.quadTo(144, hy - 22, 128, hy - 60)
        c.drawPath(d, P("#8FD3FF"))

    # ---- braços (depois da cabeça para mãos no rosto/cabeça ficarem por cima)
    manga = {"camiseta": "curta", "vestido": "curta", "uniforme": "curta", "regata": "", "colete": ""}.get(p.roupa, "longa")
    cor_manga = "#FDFEFE" if p.roupa == "jaleco" else (p.cor_roupa2 if p.roupa == "colete" else roupa)
    if p.roupa == "colete": manga = "longa"
    for lado, pose in ((-1, bracos[0]), (1, bracos[1])):
        sx, sy = lado * (sw - 4), yo + 8
        hx, hy2 = _alvo_mao(pose, lado, m, t, fase)
        ex, ey, hx, hy2 = _ik(sx, sy, hx, hy2, m["braco1"], m["braco2"], lado)
        larg = 30 * min(1.15, m["Wf"])
        c.drawLine(sx, sy, ex, ey, P(pele, larg)); c.drawLine(ex, ey, hx, hy2, P(pele, larg))
        c.drawCircle(hx, hy2, 22 * min(1.1, m["T"] + .2), P(pele))
        if pose == "apontar":
            dx, dy = hx - ex, hy2 - ey; n = math.hypot(dx, dy) or 1
            c.drawLine(hx, hy2, hx + dx / n * 38, hy2 + dy / n * 38, P(pele, 13))
        if pose == "comemorar":
            c.drawCircle(hx, hy2 - 6, 25, P(pele))
        if manga == "curta":
            mx, my_ = sx + (ex - sx) * .45, sy + (ey - sy) * .45
            c.drawLine(sx, sy, mx, my_, P(cor_manga, 62))
        elif manga == "longa":
            c.drawLine(sx, sy, ex, ey, P(cor_manga, larg + 18))
            fx, fy_ = ex + (hx - ex) * .82, ey + (hy2 - ey) * .82
            c.drawLine(ex, ey, fx, fy_, P(cor_manga, larg + 14))
            if p.roupa == "astronauta": c.drawCircle(hx, hy2, 26, P("#ECF0F1"))
    c.restore()
    return m

def altura(p, s=1.0):
    """altura aproximada (px) do personagem, útil para posicionar balões/objetos acima da cabeça"""
    return -(_medidas(p)["cab"] - 160) * s
