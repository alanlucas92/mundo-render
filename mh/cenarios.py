# Biblioteca de cenários (tela inteira 1080x1920). Todos: func(c, t=0, **opções)
# Os personagens ficam com os pés em CHAO (y=1760) por padrão; o "piso" de cada cenário começa por volta de y=1450-1560.
# Uso:  from mh.cenarios import CEN;  CEN["praia"](c, t)
import math, random
import skia
from .base import W, H, C, P, R, caminho, escuro, claro, mix, degrade, brilho, vinheta, nuvem, estrelas, texto, lerp
from .objetos import OBJ

CEN = {}
DESCRICAO = {}
def cen(nome, desc):
    def deco(f): CEN[nome] = f; DESCRICAO[nome] = desc; return f
    return deco

def _piso_madeira(c, y0=1460, cor="#7A5236"):
    c.drawRect(R(0, y0, W, H), P(cor))
    for i in range(7): c.drawLine(0, y0 + 40 + i * 75, W, y0 + 40 + i * 75, P(escuro(cor, .12), 4))
def _parede(c, cores=("#8FAFC0", "#B5CBD6"), y1=1460): degrade(c, R(0, 0, W, y1), list(cores))
def _rodape(c, y=1460, cor="#5E4636"): c.drawRect(R(0, y - 20, W, y), P(cor))
def _janela(c, x0, y0, x1, y1, ceu=("#9FD3F2", "#DDEFF7"), noite=False, cortina="#D4673A"):
    degrade(c, R(x0, y0, x1, y1), ["#0B1D3A", "#1F3A68"] if noite else list(ceu))
    if noite: c.drawCircle(x0 + (x1 - x0) * .7, y0 + 90, 40, P("#FDFEFE"))
    else: nuvem(c, x0 + (x1 - x0) * .4, y0 + 100, .7)
    c.drawRect(R(x0, y0, x1, y1), P("#5E4636", 14, False)); c.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, P("#5E4636", 10))
    if cortina:
        c.drawRect(R(x0 - 50, y0 - 30, x0 + 40, y1 + 40), P(cortina)); c.drawRect(R(x1 - 40, y0 - 30, x1 + 50, y1 + 40), P(cortina))
        c.drawRect(R(x0 - 60, y0 - 44, x1 + 60, y0 - 26), P("#4A3A30"))

def _quadro(c, x, y, w, h, cor="#3B5B7A"):
    c.drawRect(R(x, y, x + w, y + h), P("#E8E1D2")); c.drawRect(R(x + 16, y + 16, x + w - 16, y + h - 16), P(cor))
    c.drawCircle(x + w * .6, y + h * .4, min(w, h) * .14, P("#F2C14E"))
    c.drawPath(caminho([(x + 16, y + h - 16), (x + w * .4, y + h * .5), (x + w - 16, y + h - 16)]), P(escuro(cor, .3)))

# =========================================================== INTERIORES
@cen("quarto", "Quarto com cama, janela, relógio e pôster")
def quarto(c, t=0, noite=False, **k):
    _parede(c, ("#2C3E5A", "#3E5878") if noite else ("#8FAFC0", "#B5CBD6")); _piso_madeira(c); _rodape(c)
    _janela(c, 70, 330, 430, 860, noite=noite)
    _quadro(c, 560, 620, 200, 260)
    OBJ["relogio"](c, 870, 470, 1.0, t)
    c.drawRect(R(820, 900, 1040, 916), P("#4A3A30")); c.drawRect(R(840, 840, 880, 900), P("#C0392B")); c.drawRect(R(890, 860, 960, 900), P("#2E3442"))
    OBJ["cama"](c, 140, 1600, .75, t)
    if noite: c.drawRect(R(0, 0, W, H), P(C("#0A1030", 90)))

@cen("sala", "Sala de estar com sofá, TV e planta")
def sala(c, t=0, noite=False, **k):
    _parede(c, ("#D9C5A7", "#E9DCC6")); _piso_madeira(c, cor="#8B6440"); _rodape(c)
    _janela(c, 640, 330, 1000, 820, noite=noite, cortina="#7D9D6A")
    _quadro(c, 120, 380, 300, 220, "#A9746E")
    OBJ["sofa"](c, 330, 1520, .85, t, cor="#4F6D7A")
    OBJ["tv"](c, 860, 1250, .55, t); c.drawRect(R(700, 1250, 1020, 1300), P("#5D4037")); c.drawRect(R(700, 1300, 1020, 1470), P("#4E342E"))
    c.drawRoundRect(R(40, 1300, 120, 1470), 10, 10, P("#A04000")); OBJ["arbusto"](c, 80, 1310, .7, t)
    c.drawOval(R(250, 1560, 830, 1700), P("#B03A2E")); c.drawOval(R(300, 1580, 780, 1680), P("#CB4335"))

@cen("cozinha", "Cozinha com armários, geladeira e fogão")
def cozinha(c, t=0, **k):
    _parede(c, ("#F5EEDC", "#FBF7EE"))
    for i in range(12):
        for j in range(4): c.drawRect(R(i * 90, 980 + j * 90, i * 90 + 88, 980 + j * 90 + 88), P("#E8F6F3" if (i + j) % 2 else "#D1F2EB"))
    c.drawRect(R(0, 1460, W, H), P("#BFC9CA"))
    for i in range(9):
        for j in range(4): c.drawRect(R(i * 130 - (j % 2) * 65, 1460 + j * 120, i * 130 + 128 - (j % 2) * 65, 1460 + j * 120 + 118), P("#D5DBDB" if (i + j) % 2 else "#CACFD2"))
    for i in range(4): c.drawRoundRect(R(40 + i * 200, 420, 220 + i * 200, 760), 10, 10, P("#A0522D")); c.drawCircle(200 + i * 200, 590, 9, P("#F4D03F"))
    c.drawRect(R(0, 1220, 780, 1260), P("#5D6D7E")); c.drawRect(R(0, 1260, 780, 1460), P("#A0522D"))
    c.drawRect(R(420, 1180, 640, 1222), P("#2C3E50"))
    for bx in (460, 600): c.drawCircle(bx, 1200, 26, P("#E74C3C" if int(t * 2) % 2 else "#7B241C"))
    OBJ["geladeira"](c, 920, 1460, .95, t)

@cen("escritorio", "Escritório com mesas, computadores e janela de cidade")
def escritorio(c, t=0, **k):
    _parede(c, ("#D6DBDF", "#EAEDED")); c.drawRect(R(0, 1460, W, H), P("#7F8C8D"))
    degrade(c, R(60, 260, 1020, 900), ["#85C1E9", "#D6EAF8"])
    for i, h in enumerate((380, 520, 300, 450, 600, 350)): c.drawRect(R(60 + i * 165, 900 - h, 60 + i * 165 + 140, 900), P(C("#5D6D7E", 160)))
    for xx in range(60, 1030, 240): c.drawLine(xx, 260, xx, 900, P("#BDC3C7", 14))
    c.drawRect(R(60, 260, 1020, 900), P("#BDC3C7", 14, False))
    OBJ["mesa"](c, 300, 1520, .9); OBJ["computador"](c, 300, 1222, .6)
    OBJ["mesa"](c, 820, 1520, .9); OBJ["notebook"](c, 820, 1222, .7); OBJ["arbusto"](c, 1020, 1470, .6)

@cen("sala_de_aula", "Sala de aula com lousa e carteiras")
def sala_de_aula(c, t=0, lousa="", **k):
    _parede(c, ("#F7DC6F", "#F9E79F")); _piso_madeira(c, cor="#A0785A"); _rodape(c)
    c.drawRect(R(110, 300, 970, 860), P("#6E4B32")); c.drawRect(R(130, 320, 950, 840), P("#1E5631"))
    if lousa: texto(c, lousa, 540, 620, 110, "#FDFEFE", 0)
    else:
        texto(c, "2 + 2 = 4", 400, 520, 80, "#FDFEFE", 0); c.drawLine(560, 700, 880, 700, P("#FDFEFE", 5)); c.drawCircle(760, 620, 60, P("#FDFEFE", 5))
    c.drawRect(R(300, 860, 780, 880), P("#5D4037"))
    OBJ["relogio"](c, 990, 230, .55, t)
    for x in (200, 540, 880):
        c.drawRect(R(x - 120, 1340, x + 120, 1370), P("#A0522D")); c.drawRect(R(x - 100, 1370, x - 84, 1520), P("#5D4037")); c.drawRect(R(x + 84, 1370, x + 100, 1520), P("#5D4037"))

@cen("hospital", "Quarto de hospital com leito e monitor")
def hospital(c, t=0, **k):
    _parede(c, ("#D4EFDF", "#E9F7EF")); c.drawRect(R(0, 1460, W, H), P("#D5DBDB"))
    for i in range(8): c.drawLine(i * 150, 1460, i * 150 - 200, H, P("#BFC9CA", 3))
    c.drawRect(R(0, 1000, W, 1020), P("#A9DFBF"))
    OBJ["monitor_cardiaco"](c, 880, 1150, .9, t)
    c.drawRoundRect(R(60, 1200, 700, 1280), 20, 20, P("#FDFEFE")); c.drawRect(R(60, 1280, 700, 1330), P("#AEB6BF"))
    c.drawRoundRect(R(80, 1170, 220, 1220), 20, 20, P("#FDFEFE")); c.drawRect(R(40, 1080, 70, 1520), P("#AEB6BF")); c.drawRect(R(690, 1180, 720, 1520), P("#AEB6BF"))
    c.drawRoundRect(R(250, 1180, 690, 1260), 20, 20, P("#85C1E9"))
    c.drawRect(R(780, 600, 960, 640), P("#E74C3C")); c.drawRect(R(850, 530, 890, 710), P("#E74C3C"))
    c.drawRect(R(720, 560, 1020, 680), P(C("#FFFFFF", 0)))

@cen("laboratorio", "Laboratório com bancada, frascos e tela")
def laboratorio(c, t=0, **k):
    _parede(c, ("#1B2631", "#283747")); c.drawRect(R(0, 1460, W, H), P("#17202A"))
    for i in range(12): c.drawLine(i * 100, 1460, i * 100 - 300, H, P("#212F3D", 3))
    c.drawRoundRect(R(120, 250, 960, 750), 20, 20, P("#0E6655")); c.drawRoundRect(R(140, 270, 940, 730), 14, 14, P("#117A65"))
    pa = skia.Path(); pa.moveTo(160, 600)
    for i in range(78): pa.lineTo(160 + i * 10, 600 - 120 * math.sin(i * .25 + t * 3) * math.exp(-((i - 40) ** 2) / 600))
    c.drawPath(pa, P("#58D68D", 6))
    for i in range(5): c.drawCircle(220 + i * 160, 340, 24, P(C("#A3E4D7", int(120 + 120 * math.sin(t * 3 + i)))))
    c.drawRect(R(0, 1180, W, 1220), P("#D5D8DC")); c.drawRect(R(30, 1220, 1050, 1460), P("#5D6D7E"))
    for i, col in enumerate(("#8E44AD", "#27AE60", "#E67E22", "#3498DB")): OBJ["frasco"](c, 170 + i * 250, 1180, .6, t + i, cor=col)

@cen("academia", "Academia com espelho, halteres e timer")
def academia(c, t=0, **k):
    _parede(c, ("#ECF0F1", "#F8F9F9")); c.drawRect(R(0, 1430, W, H), P("#2C2C2C"))
    c.drawRect(R(0, 1380, W, 1430), P("#E74C3C"))
    c.drawRect(R(60, 300, 640, 1300), P("#D6EAF8")); c.drawRect(R(60, 300, 640, 1300), P("#AEB6BF", 14, False))
    c.drawLine(200, 400, 120, 560, P(C("#FFFFFF", 200), 20)); c.drawLine(300, 400, 160, 680, P(C("#FFFFFF", 160), 12))
    OBJ["contador"](c, 860, 420, .7, t, valor=f"00:{int(t) % 60:02d}")
    for yy in (760, 920, 1080):
        c.drawRect(R(700, yy + 60, 1040, yy + 74), P("#5D6D7E"))
        for i in range(5): c.drawRoundRect(R(720 + i * 64, yy, 760 + i * 64, yy + 60), 10, 10, P("#1C1C1C"))
    OBJ["halter"](c, 200, 1600, .9)

@cen("supermercado", "Corredor de supermercado com prateleiras")
def supermercado(c, t=0, **k):
    _parede(c, ("#FDFEFE", "#F2F3F4")); c.drawRect(R(0, 1460, W, H), P("#E5E8E8"))
    for i in range(8): c.drawLine(0, 1460 + i * 70, W, 1460 + i * 70, P("#D5D8DC", 3))
    rnd = random.Random(5); cores = ["#E74C3C", "#F4D03F", "#27AE60", "#3498DB", "#E67E22", "#8E44AD", "#FDFEFE"]
    for side in (0, 1):
        x0 = 20 if side == 0 else 560
        c.drawRect(R(x0, 380, x0 + 500, 1460), P("#ABB2B9"))
        for j in range(5):
            yy = 420 + j * 205; c.drawRect(R(x0 + 10, yy + 170, x0 + 490, yy + 190), P("#7F8C8D"))
            x = x0 + 20
            while x < x0 + 470:
                w = rnd.uniform(40, 80); h = rnd.uniform(90, 160); c.drawRoundRect(R(x, yy + 170 - h, x + w - 6, yy + 170), 6, 6, P(rnd.choice(cores))); x += w
    c.drawRect(R(0, 200, W, 260), P("#C0392B")); texto(c, "OFERTAS", 540, 252, 56, "#FFFFFF", 0)

@cen("palco", "Palco com cortinas e holofotes (shows, prêmios, discursos)")
def palco(c, t=0, **k):
    c.drawRect(R(0, 0, W, H), P("#1A0A1F"))
    for i in range(3):
        a = 0.3 * math.sin(t * .8 + i); x = 200 + i * 340
        c.drawPath(caminho([(x - 20, 0), (x + 20, 0), (540 + a * 300 + 220, 1700), (540 + a * 300 - 220, 1700)]), P(C("#F9E79F", 45)))
    c.drawRect(R(0, 1460, W, H), P("#5D4037")); c.drawRect(R(0, 1460, W, 1490), P("#8D6E63"))
    for side in (-1, 1):
        x0 = 0 if side < 0 else W - 230
        c.drawRect(R(x0, 0, x0 + 230, 1470), P("#922B21"))
        for i in range(5): c.drawLine(x0 + 25 + i * 45, 0, x0 + 25 + i * 45, 1470, P("#7B241C", 10))
    c.drawRect(R(0, 0, W, 170), P("#922B21"))
    for i in range(10): c.drawArc(R(i * 108, 100, i * 108 + 108, 240), 0, 180, True, P("#7B241C"))
    brilho(c, 540, 1600, 450, "#F9E79F", 90)

@cen("prisao", "Cela de prisão com grades")
def prisao(c, t=0, **k):
    _parede(c, ("#7B7D7D", "#909497")); c.drawRect(R(0, 1460, W, H), P("#616A6B"))
    rnd = random.Random(2)
    for j in range(14):
        for i in range(7): c.drawRect(R(i * 170 - (j % 2) * 85, j * 105, i * 170 + 166 - (j % 2) * 85, j * 105 + 101), P(C(rnd.choice(["#808B96", "#85929E", "#7F8C8D"]), 255)))
    c.drawRect(R(380, 250, 700, 480), P("#1B2631"))
    for xx in range(400, 700, 50): c.drawLine(xx, 250, xx, 480, P("#566573", 12))
    brilho(c, 540, 365, 300, "#F9E79F", 60)
    c.drawRect(R(0, 1350, 420, 1470), P("#566573")); c.drawRect(R(20, 1320, 400, 1350), P("#ABB2B9"))

@cen("cofre_banco", "Cofre de banco com barras de ouro e dinheiro")
def cofre_banco(c, t=0, **k):
    degrade(c, R(0, 0, W, 1460), ["#1C2833", "#2E4053"]); c.drawRect(R(0, 1460, W, H), P("#17202A"))
    c.drawCircle(540, 700, 420, P("#5D6D7E")); c.drawCircle(540, 700, 360, P("#85929E")); c.drawCircle(540, 700, 360, P("#2C3E50", 20))
    for i in range(8):
        a = i * math.pi / 4 + t * .3; c.drawLine(540 + math.cos(a) * 80, 700 + math.sin(a) * 80, 540 + math.cos(a) * 300, 700 + math.sin(a) * 300, P("#566573", 26))
    c.drawCircle(540, 700, 90, P("#ABB2B9"))
    for i in range(4):
        for j in range(3 - (i % 2)): c.drawPath(caminho([(60 + j * 130 + i * 30, 1460 - i * 55), (170 + j * 130 + i * 30, 1460 - i * 55), (150 + j * 130 + i * 30, 1410 - i * 55), (80 + j * 130 + i * 30, 1410 - i * 55)]), P("#F4C430"))
    OBJ["saco_dinheiro"](c, 880, 1470, .9)

@cen("castelo_interior", "Salão do trono com tochas e tapete")
def castelo_interior(c, t=0, **k):
    c.drawRect(R(0, 0, W, 1460), P("#5D6D7E"))
    for j in range(15):
        for i in range(6): c.drawRect(R(i * 200 - (j % 2) * 100, j * 100, i * 200 + 196 - (j % 2) * 100, j * 100 + 96), P("#626F7C" if (i + j) % 3 else "#57636F"))
    c.drawRect(R(0, 1460, W, H), P("#4D5656")); c.drawPath(caminho([(400, 1460), (680, 1460), (900, H), (180, H)]), P("#922B21"))
    for x in (130, 950):
        c.drawRect(R(x - 15, 600, x + 15, 760), P("#5D4037")); OBJ["fogo"](c, x, 610, .45, t); brilho(c, x, 540, 260, "#F39C12", 90)
    for x in (330, 750): c.drawRect(R(x - 90, 120, x + 90, 900), P("#922B21")); c.drawPath(caminho([(x - 90, 900), (x, 980), (x + 90, 900)]), P("#922B21"))
    c.drawRoundRect(R(410, 900, 670, 1440), 30, 30, P("#B7950B")); c.drawRoundRect(R(440, 1000, 640, 1440), 20, 20, P("#922B21"))
    OBJ["coroa"] if False else None

# =========================================================== CIDADE
@cen("rua", "Rua de bairro com casas, poste e calçada (dia ou noite)")
def rua(c, t=0, noite=False, **k):
    degrade(c, R(0, 0, W, 1500), ["#0B1D3A", "#2E4A7D"] if noite else ["#6DC3F2", "#CDEFFD"])
    if noite: estrelas(c, t); c.drawCircle(850, 260, 70, P("#FDFEFE"))
    else: c.drawCircle(860, 230, 80, P("#FFE9A8")); nuvem(c, 250, 250, 1.1); nuvem(c, 700, 420, .8)
    OBJ["casa"](c, 230, 1460, .85, t, noite=noite); OBJ["casa"](c, 800, 1460, .9, t, cor="#D6EAF8", telhado="#2E4053", noite=noite)
    OBJ["arvore"](c, 520, 1470, .7, t)
    c.drawRect(R(0, 1460, W, 1540), P("#BFC9CA")); c.drawRect(R(0, 1540, W, H), P("#566573"))
    for i in range(6): c.drawRect(R(i * 200 + 40, 1720, i * 200 + 150, 1736), P("#F4F6F7"))
    OBJ["poste"](c, 960, 1530, .85, t, aceso=noite)
    if noite: c.drawRect(R(0, 0, W, H), P(C("#0A1030", 60)))

@cen("cidade", "Avenida de cidade grande com prédios")
def cidade(c, t=0, noite=False, **k):
    degrade(c, R(0, 0, W, 1500), ["#0B1D3A", "#34495E"] if noite else ["#5DADE2", "#D6EAF8"])
    if noite: estrelas(c, t, 40)
    else: nuvem(c, 300, 200, 1.0); nuvem(c, 820, 330, .9)
    for i, (h, col) in enumerate(((9, "#85929E"), (13, "#5D6D7E"), (7, "#7F8C8D"), (15, "#566573"), (10, "#839192"))):
        OBJ["predio"](c, 110 + i * 215, 1470, .95, t, cor=col, andares=h, noite=noite, seed=i)
    c.drawRect(R(0, 1460, W, 1530), P("#ABB2B9")); c.drawRect(R(0, 1530, W, H), P("#424949"))
    for i in range(6): c.drawRect(R(i * 200 + 40 - (t * 300) % 200, 1720, i * 200 + 150 - (t * 300) % 200, 1736), P("#F7DC6F"))

@cen("cidade_futurista", "Cidade do futuro com neon e carros voadores")
def cidade_futurista(c, t=0, **k):
    degrade(c, R(0, 0, W, H), ["#120A2E", "#3B1C5A", "#7A2E6E"]); estrelas(c, t)
    c.drawCircle(820, 300, 110, P(C("#F9D7FF", 60))); c.drawCircle(820, 300, 80, P(C("#FDE7FF", 200)))
    rnd = random.Random(3)
    for layer, (col, base, hmin, hmax) in enumerate((("#2A1846", 1500, 500, 900), ("#1C1033", 1560, 350, 750))):
        x = -40
        while x < W:
            bw = rnd.uniform(110, 190); bh = rnd.uniform(hmin, hmax); nc = rnd.choice(["#22D3EE", "#F472B6", "#A78BFA"])
            c.drawRect(R(x, base - bh, x + bw - 14, H), P(col)); c.drawRect(R(x, base - bh, x + bw - 14, base - bh + 8), P(nc))
            for wy in range(int(base - bh + 40), int(base), 46):
                for wx in range(int(x + 16), int(x + bw - 34), 34):
                    if rnd.random() < .45: c.drawRect(R(wx, wy, wx + 16, wy + 22), P(C(nc, 150 if layer else 90)))
            x += bw
    c.drawRect(R(0, 1560, W, H), P("#0F0A1E")); c.drawLine(0, 1562, W, 1562, P("#22D3EE", 6))
    for i, (yy, sp, col, s) in enumerate(((420, 420, "#22D3EE", .8), (640, -320, "#F472B6", .6), (300, 260, "#A78BFA", .5))):
        x = (t * abs(sp) + i * 400) % (W + 600) - 300
        if sp < 0: x = W - x
        c.save(); c.translate(x, yy)
        if sp < 0: c.scale(-1, 1)
        OBJ["carro_voador"](c, 0, 0, s, t, cor=col); c.restore()

@cen("vila_medieval", "Vila medieval com casas enxaimel e castelo ao fundo")
def vila_medieval(c, t=0, **k):
    degrade(c, R(0, 0, W, 1500), ["#85C1E9", "#EBF5FB"]); nuvem(c, 250, 230, 1.1)
    c.drawPath(caminho([(0, 1100), (300, 900), (650, 1050), (1080, 880), (1080, 1500), (0, 1500)]), P("#7DCEA0"))
    OBJ["castelo"](c, 760, 1080, .55, t)
    for x, w, h in ((40, 300, 420), (380, 320, 380), (740, 300, 450)):
        c.drawRect(R(x, 1470 - h, x + w, 1470), P("#F5EEDC"))
        for lx in (x, x + w / 2, x + w): c.drawLine(lx, 1470 - h, lx, 1470, P("#5D4037", 16))
        c.drawLine(x, 1470 - h / 2, x + w, 1470 - h / 2, P("#5D4037", 16)); c.drawLine(x, 1470 - h, x + w / 2, 1470 - h / 2, P("#5D4037", 12))
        c.drawPath(caminho([(x - 30, 1470 - h), (x + w / 2, 1470 - h - 220), (x + w + 30, 1470 - h)]), P("#8E5B3E"))
        c.drawRect(R(x + w / 2 - 50, 1330, x + w / 2 + 50, 1470), P("#4A2A14"))
    c.drawRect(R(0, 1460, W, H), P("#A6896B"))
    rnd = random.Random(1)
    for _ in range(40): x, y = rnd.uniform(0, W), rnd.uniform(1480, H); c.drawOval(R(x - 40, y - 16, x + 40, y + 16), P("#8C7259"))

@cen("egito", "Deserto do Egito antigo com pirâmides")
def egito(c, t=0, **k):
    degrade(c, R(0, 0, W, 1350), ["#F5B041", "#FAD7A0"]); c.drawCircle(820, 280, 110, P("#FDFEFE")); brilho(c, 820, 280, 300, "#FFF5D6", 150)
    OBJ["piramide"](c, 300, 1350, 1.2); OBJ["piramide"](c, 820, 1350, .8); OBJ["piramide"](c, 620, 1350, .45)
    pa = skia.Path(); pa.moveTo(0, 1350); pa.quadTo(540, 1250, W, 1360); pa.lineTo(W, H); pa.lineTo(0, H); pa.close(); c.drawPath(pa, P("#E9C46A"))
    for i in range(4): pa = skia.Path(); pa.moveTo(0, 1500 + i * 110); pa.quadTo(540, 1460 + i * 110, W, 1520 + i * 110); c.drawPath(pa, P("#D4A84B", 5))
    OBJ["cacto"] if False else None

@cen("roma_antiga", "Roma antiga com coliseu e colunas")
def roma_antiga(c, t=0, **k):
    degrade(c, R(0, 0, W, 1460), ["#5DADE2", "#EBF5FB"]); nuvem(c, 200, 200)
    c.drawRect(R(80, 520, 1000, 1300), P("#D7BDA0"))
    for j in range(3):
        for i in range(7): c.drawRoundRect(R(110 + i * 128, 560 + j * 240, 190 + i * 128, 740 + j * 240), 40, 40, P("#8B6F4E"))
        c.drawRect(R(80, 520 + j * 240, 1000, 540 + j * 240), P("#C4A484"))
    c.drawRect(R(0, 1300, W, H), P("#D5C4A1"))
    for x in (90, 990):
        c.drawRect(R(x - 45, 860, x + 45, 1470), P("#F2F3F4"))
        for i in range(4): c.drawLine(x - 30 + i * 20, 870, x - 30 + i * 20, 1460, P("#D5D8DC", 4))
        c.drawRect(R(x - 65, 830, x + 65, 870), P("#E5E7E9")); c.drawRect(R(x - 65, 1460, x + 65, 1490), P("#E5E7E9"))

@cen("pre_historia", "Pré-história com vulcão, samambaias e céu laranja")
def pre_historia(c, t=0, **k):
    degrade(c, R(0, 0, W, 1460), ["#E67E22", "#F5CBA7"])
    c.drawPath(caminho([(300, 1300), (560, 650), (680, 650), (960, 1300)]), P("#6E2C00")); c.drawPath(caminho([(560, 650), (680, 650), (650, 760), (590, 740)]), P("#E74C3C"))
    OBJ["fumaca"](c, 620, 620, 1.6, t)
    c.drawRect(R(0, 1280, W, H), P("#7D6608")); c.drawRect(R(0, 1450, W, H), P("#6E5C0C"))
    for x in (60, 980, 200):
        for a in range(-60, 61, 30):
            pa = skia.Path(); pa.moveTo(x, 1500); pa.quadTo(x + a * 3, 1300, x + a * 5, 1250 + abs(a) * 2); c.drawPath(pa, P("#196F3D", 22))
    OBJ["pedra"](c, 820, 1520, 1.0)

# =========================================================== NATUREZA
@cen("praia", "Praia ensolarada com mar, coqueiro e gaivotas")
def praia(c, t=0, caravela=False, **k):
    degrade(c, R(0, 0, W, 920), ["#5BB4E8", "#BFE8FA"]); c.drawCircle(860, 250, 90, P("#FFE9A8")); brilho(c, 860, 250, 260, "#FFF4C9", 120)
    for i, (bx, by) in enumerate(((200, 260), (330, 200), (560, 300))): OBJ["passaro"](c, bx + t * 25, by, 1, t + i)
    c.drawRect(R(0, 900, W, 1210), P("#2A7FB8"))
    for i in range(7):
        wy = 950 + i * 38; off = (t * 40 * (1 + i * .2)) % 160
        for wx in range(-160, W + 160, 160): c.drawLine(wx + off, wy, wx + off + 60, wy, P(C("#7CC4EE", 160), 5))
    if caravela: OBJ["caravela"](c, 720 - t * 18, 990, .9, t)
    pa = skia.Path(); pa.moveTo(0, 1180); pa.quadTo(540, 1140, W, 1190); pa.lineTo(W, H); pa.lineTo(0, H); pa.close(); c.drawPath(pa, P("#EFD39E"))
    OBJ["coqueiro"](c, 120, 1560, 1.0, t)

@cen("floresta", "Floresta com árvores, arbustos e raios de sol")
def floresta(c, t=0, **k):
    degrade(c, R(0, 0, W, 1460), ["#A9DFBF", "#E9F7EF"])
    for i, x in enumerate((60, 320, 600, 900)): OBJ["pinheiro"](c, x, 1300, 1.3, t, cor="#7DCEA0")
    for i in range(4): c.drawPath(caminho([(200 + i * 220, 0), (260 + i * 220, 0), (120 + i * 220, 1460), (40 + i * 220, 1460)]), P(C("#FFFFFF", 40)))
    c.drawRect(R(0, 1400, W, H), P("#58D68D")); c.drawRect(R(0, 1500, W, H), P("#52BE80"))
    OBJ["arvore"](c, 110, 1520, 1.3, t, cor="#229954"); OBJ["arvore"](c, 990, 1520, 1.2, t, cor="#1E8449")
    for x in (300, 760): OBJ["arbusto"](c, x, 1520, .9, t)
    for x in (430, 650): OBJ["flor"](c, x, 1560, .8, t, cor="#F1948A")

@cen("montanha_neve", "Montanhas nevadas com pinheiros")
def montanha_neve(c, t=0, **k):
    degrade(c, R(0, 0, W, 1460), ["#5499C7", "#D6EAF8"])
    c.drawPath(caminho([(-100, 1300), (300, 500), (700, 1300)]), P("#5D6D7E")); c.drawPath(caminho([(220, 660), (300, 500), (380, 660), (330, 630), (300, 680), (260, 630)]), P("#FDFEFE"))
    c.drawPath(caminho([(400, 1300), (800, 420), (1200, 1300)]), P("#4D5656")); c.drawPath(caminho([(710, 620), (800, 420), (890, 620), (840, 590), (800, 650), (760, 590)]), P("#FDFEFE"))
    c.drawRect(R(0, 1250, W, H), P("#F4F6F7"))
    for x in (100, 330, 880, 1010): OBJ["pinheiro"](c, x, 1450, .8, t, cor="#1E8449", neve=True)
    rnd = random.Random(4)
    for _ in range(70): x, y = rnd.uniform(0, W), (rnd.uniform(0, H) + t * 120) % H; c.drawCircle(x + math.sin(t + y) * 10, y, rnd.uniform(3, 7), P(C("#FFFFFF", 220)))

@cen("deserto", "Deserto com cactos, dunas e sol forte")
def deserto(c, t=0, **k):
    degrade(c, R(0, 0, W, 1400), ["#F0B27A", "#FDEBD0"]); c.drawCircle(540, 380, 150, P("#FDFEFE")); brilho(c, 540, 380, 400, "#FDEBD0", 150)
    for i, (y0, col) in enumerate(((1250, "#E59866"), (1350, "#EDBB99"), (1460, "#F0B27A"))):
        pa = skia.Path(); pa.moveTo(0, y0); pa.quadTo(300, y0 - 120 + i * 30, 600, y0); pa.quadTo(850, y0 + 80, W, y0 - 40); pa.lineTo(W, H); pa.lineTo(0, H); pa.close(); c.drawPath(pa, P(col))
    OBJ["cacto"](c, 140, 1560, 1.0); OBJ["cacto"](c, 950, 1480, .6)

@cen("fazenda", "Fazenda com celeiro vermelho, cerca e campo")
def fazenda(c, t=0, **k):
    degrade(c, R(0, 0, W, 1300), ["#85C1E9", "#EBF5FB"]); c.drawCircle(150, 230, 80, P("#F9E79F")); nuvem(c, 700, 250)
    c.drawPath(caminho([(0, 1150), (500, 1000), (1080, 1120), (1080, 1460), (0, 1460)]), P("#82E0AA"))
    c.drawRect(R(560, 900, 960, 1300), P("#C0392B")); c.drawPath(caminho([(530, 910), (760, 720), (990, 910)]), P("#922B21"))
    c.drawRect(R(690, 1100, 830, 1300), P("#FDFEFE")); c.drawLine(690, 1100, 830, 1300, P("#FDFEFE", 12)); c.drawLine(830, 1100, 690, 1300, P("#FDFEFE", 12))
    c.drawRect(R(0, 1280, W, H), P("#58D68D"))
    for i in range(12): c.drawRect(R(i * 95, 1340, i * 95 + 18, 1470), P("#F5EEDC"))
    for yy in (1370, 1430): c.drawRect(R(0, yy, W, yy + 16), P("#F5EEDC"))
    OBJ["vaca"](c, 300, 1330, .55, t)

@cen("parque", "Parque da cidade com banco, árvores e lago")
def parque(c, t=0, **k):
    degrade(c, R(0, 0, W, 1300), ["#76D7C4", "#E8F8F5"]); nuvem(c, 300, 240); nuvem(c, 800, 380, .7)
    for x in (100, 400, 700, 1000): OBJ["predio"](c, x, 1100, .55, t, cor="#AAB7B8", andares=7, seed=x)
    c.drawRect(R(0, 1080, W, H), P("#7DCEA0"))
    c.drawOval(R(500, 1180, 1150, 1360), P("#5DADE2")); c.drawOval(R(560, 1210, 1080, 1320), P("#85C1E9"))
    OBJ["arvore"](c, 120, 1430, 1.0, t); OBJ["banco_praca"](c, 380, 1470, .8); OBJ["poste"](c, 980, 1480, .7)
    c.drawPath(caminho([(300, H), (500, 1460), (620, 1460), (900, H)]), P("#E5D3B3"))

@cen("fundo_do_mar", "Fundo do mar com peixes, algas e bolhas")
def fundo_do_mar(c, t=0, **k):
    degrade(c, R(0, 0, W, H), ["#1A5276", "#154360", "#0B2A40"])
    for i in range(4): c.drawPath(caminho([(150 + i * 250, 0), (230 + i * 250, 0), (100 + i * 250 + math.sin(t + i) * 40, 1400), (20 + i * 250, 1400)]), P(C("#AED6F1", 25)))
    pa = skia.Path(); pa.moveTo(0, 1500); pa.quadTo(540, 1420, W, 1520); pa.lineTo(W, H); pa.lineTo(0, H); pa.close(); c.drawPath(pa, P("#D4AC0D"))
    for x in (80, 200, 880, 1000):
        al = skia.Path(); al.moveTo(x, 1520)
        for i in range(1, 9): al.lineTo(x + math.sin(t * 2 + i * .8 + x) * 25, 1520 - i * 70)
        c.drawPath(al, P("#1E8449", 20))
    for i, (x, y, col) in enumerate(((300, 600, "#F39C12"), (750, 900, "#E74C3C"), (500, 1200, "#F4D03F"))): OBJ["peixe"](c, (x + t * 60 * (1 + i * .3)) % (W + 200) - 100, y, .9, t + i, cor=col)
    rnd = random.Random(9)
    for _ in range(25): x = rnd.uniform(0, W); y = (rnd.uniform(0, H) - t * 150) % H; c.drawCircle(x, y, rnd.uniform(6, 16), P(C("#D6EAF8", 140), 3))
    OBJ["pedra"](c, 620, 1560, 1.2)

@cen("espaco", "Espaço sideral com planetas e estrelas")
def espaco(c, t=0, **k):
    c.drawRect(R(0, 0, W, H), P("#070B1F")); estrelas(c, t, 160, area=(0, 0, W, H))
    brilho(c, 300, 600, 600, "#5B2C6F", 90); brilho(c, 800, 1300, 500, "#1A5276", 90)
    c.drawCircle(820, 420, 160, P("#E67E22")); c.drawOval(R(600, 390, 1040, 450), P(C("#F5CBA7", 180), 12))
    c.drawCircle(820, 420, 160, P(C("#000000", 0)))
    c.drawCircle(160, 1250, 90, P("#5DADE2")); c.drawCircle(130, 1220, 30, P("#58D68D"))
    c.drawCircle(540, 2350, 900, P("#7F8C8D"));
    for x, y, r in ((300, 1600, 60), (700, 1550, 40), (520, 1700, 80)): c.drawCircle(x, y, r, P("#626567"))

@cen("lua", "Superfície da Lua com a Terra no céu")
def lua(c, t=0, **k):
    c.drawRect(R(0, 0, W, H), P("#05060F")); estrelas(c, t, 140, area=(0, 0, W, 1300))
    c.drawCircle(780, 400, 170, P("#2E86C1")); c.drawPath(caminho([(700, 320), (780, 300), (820, 380), (760, 450), (690, 420)]), P("#28B463"))
    c.drawPath(caminho([(830, 470), (900, 450), (920, 520), (860, 540)]), P("#28B463")); nuvem(c, 760, 500, .5)
    pa = skia.Path(); pa.moveTo(0, 1350); pa.quadTo(540, 1250, W, 1380); pa.lineTo(W, H); pa.lineTo(0, H); pa.close(); c.drawPath(pa, P("#B3B6B7"))
    for x, y, r in ((200, 1500, 80), (800, 1450, 50), (600, 1800, 110), (950, 1700, 60)):
        c.drawOval(R(x - r, y - r * .35, x + r, y + r * .35), P("#909497")); c.drawOval(R(x - r * .8, y - r * .25, x + r * .8, y + r * .25), P("#A6ACAF"))
    OBJ["bandeira"](c, 900, 1400, .7, t * 0)

@cen("ceu", "Céu aberto com nuvens (cenas voando, sonho)")
def ceu(c, t=0, **k):
    degrade(c, R(0, 0, W, H), ["#3498DB", "#AED6F1", "#EBF5FB"])
    for i, (x, y, s) in enumerate(((200, 300, 1.4), (800, 500, 1.0), (300, 900, 1.2), (850, 1200, 1.6), (150, 1600, 1.1), (700, 1750, 1.3))):
        nuvem(c, (x + t * 40 * s) % (W + 400) - 200, y, s)

# =========================================================== ESPECIAIS / EFEITOS
@cen("blueprint", "Fundo azul quadriculado estilo explicação técnica")
def blueprint(c, t=0, **k):
    c.drawRect(R(0, 0, W, H), P("#3D6FA3"))
    for g in range(0, H, 60): c.drawLine(g, 0, g, H, P(C("#5D8CC0", 120), 2)); c.drawLine(0, g, W, g, P(C("#5D8CC0", 120), 2))
    for g in range(0, H, 300): c.drawLine(g, 0, g, H, P(C("#7FA6D3", 150), 3)); c.drawLine(0, g, W, g, P(C("#7FA6D3", 150), 3))

@cen("portal", "Túnel/portal giratório (viagem no tempo, teletransporte, sonho)")
def portal(c, t=0, cores=("#6C2BD9", "#22D3EE", "#F0ABFC"), fundo="#0E0726", **k):
    c.drawRect(R(0, 0, W, H), P(fundo)); brilho(c, W / 2, H * .45, 900, cores[0], 200)
    for i in range(34):
        r = 40 + i * 32; a0 = (t * (240 - i * 4) + i * 37) % 360
        c.drawArc(R(W / 2 - r, H * .45 - r, W / 2 + r, H * .45 + r), a0, 70 + (i * 13) % 90, False, P(C(cores[i % 3], 170), 10 + i % 4 * 3))
    brilho(c, W / 2, H * .45, 240, "#FFFFFF", 230)
    rnd = random.Random(int(t * 30))
    for _ in range(26):
        a = rnd.random() * math.tau; d = rnd.uniform(120, 1100); x, y = W / 2 + math.cos(a) * d, H * .45 + math.sin(a) * d
        c.drawLine(x, y, x - math.cos(a) * 60, y - math.sin(a) * 60, P(C("#FFFFFF", 180), 4))

@cen("holofote", "Fundo escuro com holofote (momentos dramáticos, revelação)")
def holofote(c, t=0, cor="#3A3A48", **k):
    c.drawRect(R(0, 0, W, H), P("#101015"))
    c.drawPath(caminho([(470, 0), (610, 0), (900, 1800), (180, 1800)]), P(C("#FFFFFF", 22)))
    c.drawOval(R(200, 1700, 880, 1840), P(C("#FFFFFF", 40))); brilho(c, 540, 1150, 750, cor, 255); vinheta(c, 200)

@cen("raios_cta", "Fundo de raios girando (chamada final, comemoração)")
def raios_cta(c, t=0, cor1="#F59E0B", cor2="#FBBF24", **k):
    c.drawRect(R(0, 0, W, H), P(cor1))
    for i in range(16):
        a0 = t * 12 + i * 22.5; rp = skia.Path(); rp.moveTo(W / 2, 900)
        for a in (a0, a0 + 11): rp.lineTo(W / 2 + math.cos(math.radians(a)) * 2000, 900 + math.sin(math.radians(a)) * 2000)
        rp.close(); c.drawPath(rp, P(cor2))
    brilho(c, W / 2, 900, 700, "#FDE68A", 200)

@cen("velocidade", "Linhas de velocidade (ação, susto, correria)")
def velocidade(c, t=0, cor="#F4F6F7", **k):
    c.drawRect(R(0, 0, W, H), P(cor)); rnd = random.Random(int(t * 20))
    for _ in range(60):
        a = rnd.random() * math.tau; d0 = rnd.uniform(350, 600); d1 = d0 + rnd.uniform(300, 900)
        c.drawLine(W / 2 + math.cos(a) * d0, H / 2 + math.sin(a) * d0, W / 2 + math.cos(a) * d1, H / 2 + math.sin(a) * d1, P("#1C1C1C", rnd.uniform(3, 10)))

@cen("cor_solida", "Fundo liso com leve degradê (closes, explicações)")
def cor_solida(c, t=0, cor="#F5B041", **k):
    degrade(c, R(0, 0, W, H), [claro(cor, .25), cor, escuro(cor, .2)]); vinheta(c, 90)

@cen("noite_estrelada", "Céu noturno com lua (sonhos, reflexão, mistério)")
def noite_estrelada(c, t=0, **k):
    degrade(c, R(0, 0, W, H), ["#0B0F2B", "#1B2A5A", "#2E4A7D"]); estrelas(c, t, 200, area=(0, 0, W, 1500))
    c.drawCircle(780, 380, 130, P("#FDFEFE")); c.drawCircle(830, 350, 120, P("#0F1640"))
    for x, h in ((0, 400), (250, 300), (520, 450), (800, 350)): c.drawPath(caminho([(x - 200, 1920), (x + 150, 1920 - h - 200), (x + 450, 1920)]), P("#0A0F24"))

@cen("tempestade", "Tempestade com chuva e raios")
def tempestade(c, t=0, **k):
    degrade(c, R(0, 0, W, H), ["#1B2631", "#34495E"])
    for x, y, s in ((200, 200, 1.6), (700, 150, 1.9), (450, 400, 1.4)): nuvem(c, x, y, s, "#566573", 255)
    if int(t * 3) % 5 == 0:
        c.drawRect(R(0, 0, W, H), P(C("#FFFFFF", 60))); c.drawPath(caminho([(600, 450), (520, 800), (600, 800), (480, 1200), (680, 720), (600, 720), (680, 450)]), P("#F9E79F"))
    rnd = random.Random(int(t * 15))
    for _ in range(120): x, y = rnd.uniform(0, W), rnd.uniform(0, H); c.drawLine(x, y, x - 14, y + 50, P(C("#AED6F1", 140), 3))
    c.drawRect(R(0, 1500, W, H), P("#212F3D"))
