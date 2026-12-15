# Biblioteca de objetos. Todos: func(c, x, y, s=1, t=0, **opções)
# (x,y) = ponto de apoio no CHÃO (centro da base) para objetos "de chão"; centro do objeto para ícones.
# Uso:  from mh.objetos import OBJ;  OBJ["carro"](c, 500, 1700, s=1, t=t, cor="#C0392B")
import math, random
import skia
from .base import C, P, R, caminho, escuro, claro, mix, fonte, texto, brilho, clamp

OBJ = {}
def obj(nome):
    def deco(f): OBJ[nome] = f; return f
    return deco

def _st(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)

# ================= VEÍCULOS =================
@obj("carro")
def carro(c, x, y, s=1, t=0, cor="#C0392B", movendo=False, **k):
    _st(c, x, y, s)
    c.drawOval(R(-230, -14, 230, 14), P(C("#000000", 50)))
    c.drawRoundRect(R(-220, -150, 220, -40), 40, 40, P(cor))
    c.drawPath(caminho([(-130, -150), (-80, -240), (90, -240), (150, -150)]), P(cor))
    for x0, x1 in ((-112, -10), (10, 128)): c.drawPath(caminho([(x0, -158), (x0 + 30 if x0 < 0 else x0, -225), (x1 - 10 if x0 < 0 else x1 - 40, -225), (x1, -158)]), P("#AED6F1"))
    c.drawRect(R(205, -125, 222, -100), P("#F9E79F")); c.drawRect(R(-222, -125, -205, -100), P("#E74C3C"))
    for wx in (-130, 130):
        a = t * 12 if movendo else 0
        c.drawCircle(wx, -40, 46, P("#1C1C1C")); c.drawCircle(wx, -40, 22, P("#BDC3C7"))
        c.drawLine(wx + math.cos(a) * 20, -40 + math.sin(a) * 20, wx - math.cos(a) * 20, -40 - math.sin(a) * 20, P("#7F8C8D", 5))
    c.restore()

@obj("carro_antigo")
def carro_antigo(c, x, y, s=1, t=0, cor="#2E86C1", **k):
    _st(c, x, y, s)
    c.drawOval(R(-210, -14, 210, 14), P(C("#000000", 50)))
    pa = skia.Path(); pa.moveTo(-200, -40); pa.quadTo(-200, -130, -120, -150); pa.quadTo(-60, -260, 40, -255)
    pa.quadTo(150, -250, 190, -130); pa.quadTo(215, -100, 205, -40); pa.close(); c.drawPath(pa, P(cor))
    c.drawPath(caminho([(-90, -155), (-40, -225), (20, -225), (20, -155)]), P("#D6EAF8"))
    c.drawPath(caminho([(40, -155), (40, -225), (100, -222), (150, -155)]), P("#D6EAF8"))
    c.drawCircle(195, -100, 14, P("#F9E79F"))
    for wx in (-120, 120): c.drawCircle(wx, -40, 42, P("#1C1C1C")); c.drawCircle(wx, -40, 20, P("#ECF0F1"))
    c.restore()

@obj("carro_voador")
def carro_voador(c, x, y, s=1, t=0, cor="#22D3EE", **k):
    _st(c, x, y + math.sin(t * 3) * 10, s)
    c.drawLine(-260, 10, -90, 10, P(C(cor, 90), 16))
    c.drawRoundRect(R(-110, -36, 110, 36), 36, 36, P("#E5E7EB")); c.drawRoundRect(R(-60, -70, 60, -12), 28, 28, P("#93C5FD"))
    c.drawRect(R(-110, 8, 110, 16), P(cor)); c.drawCircle(106, 0, 10, P("#FDE68A")); c.drawOval(R(-80, 36, 80, 54), P(C(cor, 160)))
    c.restore()

@obj("onibus")
def onibus(c, x, y, s=1, t=0, cor="#F4D03F", **k):
    _st(c, x, y, s)
    c.drawRoundRect(R(-330, -300, 330, -40), 30, 30, P(cor))
    for i in range(6): c.drawRoundRect(R(-300 + i * 95, -270, -225 + i * 95, -180), 10, 10, P("#AED6F1"))
    c.drawRect(R(-330, -120, 330, -100), P(escuro(cor, .3)))
    for wx in (-210, 210): c.drawCircle(wx, -40, 48, P("#1C1C1C")); c.drawCircle(wx, -40, 22, P("#BDC3C7"))
    c.restore()

@obj("bicicleta")
def bicicleta(c, x, y, s=1, t=0, cor="#E74C3C", **k):
    _st(c, x, y, s)
    for wx in (-110, 110): c.drawCircle(wx, -80, 75, P("#1C1C1C", 12))
    c.drawPath(caminho([(-110, -80), (-20, -80), (60, -180), (-50, -180)], True), P(cor, 12))
    c.drawLine(60, -180, 110, -80, P(cor, 12)); c.drawLine(-50, -180, -60, -210, P(cor, 10)); c.drawLine(-85, -212, -35, -212, P("#1C1C1C", 14))
    c.drawLine(60, -180, 70, -225, P(cor, 10)); c.drawLine(50, -228, 95, -228, P("#1C1C1C", 10))
    c.restore()

@obj("aviao")
def aviao(c, x, y, s=1, t=0, cor="#ECF0F1", **k):
    _st(c, x, y, s)
    c.drawRoundRect(R(-260, -45, 260, 45), 45, 45, P(cor))
    c.drawPath(caminho([(-60, 0), (60, 0), (-40, 170), (-100, 170)]), P(escuro(cor, .15)))
    c.drawPath(caminho([(-60, 0), (60, 0), (-40, -150), (-100, -150)]), P(escuro(cor, .1)))
    c.drawPath(caminho([(-260, 0), (-200, 0), (-250, -110), (-280, -110)]), P("#C0392B"))
    for i in range(7): c.drawCircle(-150 + i * 50, -10, 11, P("#5DADE2"))
    c.drawPath(caminho([(230, -30), (262, 0), (230, 10)]), P("#5DADE2"))
    c.restore()

@obj("foguete")
def foguete(c, x, y, s=1, t=0, fogo=True, **k):
    _st(c, x, y, s)
    if fogo:
        f = 1 + .2 * math.sin(t * 30)
        c.drawPath(caminho([(-45, -40), (0, 120 * f), (45, -40)]), P("#F39C12")); c.drawPath(caminho([(-25, -40), (0, 60 * f), (25, -40)]), P("#F9E79F"))
    pa = skia.Path(); pa.moveTo(0, -480); pa.quadTo(95, -380, 80, -60); pa.lineTo(-80, -60); pa.quadTo(-95, -380, 0, -480); c.drawPath(pa, P("#ECF0F1"))
    c.drawPath(caminho([(-80, -200), (-150, -40), (-80, -60)]), P("#C0392B")); c.drawPath(caminho([(80, -200), (150, -40), (80, -60)]), P("#C0392B"))
    c.drawCircle(0, -300, 42, P("#2E86C1")); c.drawCircle(0, -300, 42, P("#BDC3C7", 10))
    c.drawPath(caminho([(-40, -420), (40, -420), (0, -480)]), P("#C0392B"))
    c.restore()

@obj("ovni")
def ovni(c, x, y, s=1, t=0, raio=False, **k):
    _st(c, x, y + math.sin(t * 2) * 15, s)
    if raio: c.drawPath(caminho([(-60, 20), (60, 20), (220, 700), (-220, 700)]), P(C("#F9E79F", 90)))
    c.drawCircle(0, -40, 80, P(C("#AED6F1", 220))); c.drawOval(R(-220, -40, 220, 50), P("#95A5A6"))
    c.drawOval(R(-150, 10, 150, 60), P("#7F8C8D"))
    for i in range(5): c.drawCircle(-140 + i * 70, 10, 13, P("#F4D03F" if (int(t * 6) + i) % 2 else "#E74C3C"))
    c.restore()

@obj("caravela")
def caravela(c, x, y, s=1, t=0, **k):
    _st(c, x, y + math.sin(t * 1.6) * 8, s, math.sin(t * 1.3) * 2)
    c.drawPath(caminho([(-220, -40), (240, -60), (190, 40), (-170, 40)]), P("#6B3E1F")); c.drawLine(-200, -20, 230, -38, P("#4A2A14", 8))
    for mx, mh, sw in ((-90, 300, 120), (40, 360, 150), (160, 260, 100)):
        c.drawLine(mx, -50, mx, -50 - mh, P("#4A2A14", 10))
        sp = skia.Path(); sp.moveTo(mx - sw / 2, -20 - mh); sp.quadTo(mx + 30, -50 - mh / 2, mx - sw / 2, -80)
        sp.lineTo(mx + sw / 2, -80); sp.quadTo(mx + sw / 2 + 30, -50 - mh / 2, mx + sw / 2, -20 - mh); sp.close(); c.drawPath(sp, P("#F4EEDC"))
        cy = -60 - mh / 2; c.drawRect(R(mx - 9, cy - 45, mx + 9, cy + 45), P("#C0392B")); c.drawRect(R(mx - 40, cy - 9, mx + 40, cy + 9), P("#C0392B"))
    c.restore()

@obj("barco")
def barco(c, x, y, s=1, t=0, cor="#E74C3C", **k):
    _st(c, x, y + math.sin(t * 2) * 6, s)
    c.drawPath(caminho([(-160, -60), (160, -60), (110, 20), (-110, 20)]), P(cor))
    c.drawLine(0, -60, 0, -300, P("#5D4037", 8)); c.drawPath(caminho([(8, -290), (8, -80), (140, -80)]), P("#FDFEFE"))
    c.restore()

# ================= CONSTRUÇÕES =================
@obj("casa")
def casa(c, x, y, s=1, t=0, cor="#E8D5B7", telhado="#A93226", noite=False, **k):
    _st(c, x, y, s)
    c.drawRect(R(-200, -320, 200, 0), P(cor))
    c.drawPath(caminho([(-240, -310), (0, -500), (240, -310)]), P(telhado))
    c.drawRect(R(-50, -170, 50, 0), P("#6E4B32")); c.drawCircle(30, -85, 7, P("#F4D03F"))
    for wx in (-140, 90):
        c.drawRect(R(wx, -250, wx + 60, -180), P("#FFE8A3" if noite else "#AED6F1")); c.drawRect(R(wx, -250, wx + 60, -180), P("#5D4037", 8, False))
    c.drawRect(R(110, -470, 160, -380), P(escuro(telhado, .2)))
    c.restore()

@obj("predio")
def predio(c, x, y, s=1, t=0, cor="#5D6D7E", andares=8, noite=False, seed=1, **k):
    _st(c, x, y, s); r = random.Random(seed); h = andares * 90 + 40
    c.drawRect(R(-130, -h, 130, 0), P(cor)); c.drawRect(R(-140, -h - 20, 140, -h), P(escuro(cor, .25)))
    for i in range(andares):
        for j in range(3):
            lit = r.random() < (.55 if noite else 1)
            c.drawRect(R(-100 + j * 75, -h + 30 + i * 90, -55 + j * 75, -h + 85 + i * 90), P("#FFE8A3" if noite and lit else ("#2C3E50" if noite else "#AED6F1")))
    c.restore()

@obj("castelo")
def castelo(c, x, y, s=1, t=0, cor="#95A5A6", **k):
    _st(c, x, y, s)
    c.drawRect(R(-300, -400, 300, 0), P(cor))
    for tx in (-300, 300):
        c.drawRect(R(tx - 80, -600, tx + 80, 0), P(escuro(cor, .1))); c.drawPath(caminho([(tx - 100, -600), (tx, -780), (tx + 100, -600)]), P("#2E4053"))
        c.drawRoundRect(R(tx - 20, -500, tx + 20, -430), 20, 20, P("#1C2833"))
    for i in range(7): c.drawRect(R(-300 + i * 90, -440, -255 + i * 90, -400), P(cor))
    c.drawPath(caminho([(-80, 0), (-80, -180), (0, -250), (80, -180), (80, 0)]), P("#4A2A14"))
    c.drawLine(300, -780, 300, -880, P("#2C3E50", 6)); c.drawPath(caminho([(300, -880), (380, -850), (300, -820)]), P("#C0392B"))
    c.restore()

@obj("piramide")
def piramide(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s)
    c.drawPath(caminho([(-400, 0), (0, -480), (400, 0)]), P("#E3B964")); c.drawPath(caminho([(0, -480), (400, 0), (120, 0)]), P("#C99A45"))
    for i in range(1, 8): yy = -i * 60; c.drawLine(-400 + i * 50, yy, 400 - i * 50, yy, P("#B8893C", 3))
    c.restore()

@obj("tenda")
def tenda(c, x, y, s=1, t=0, cor="#E74C3C", **k):
    _st(c, x, y, s)
    c.drawPath(caminho([(-220, 0), (0, -280), (220, 0)]), P(cor)); c.drawPath(caminho([(-60, 0), (0, -200), (60, 0)]), P("#2C1810"))
    c.restore()

@obj("porta")
def porta(c, x, y, s=1, t=0, cor="#6E4B32", aberta=False, **k):
    _st(c, x, y, s)
    c.drawRect(R(-110, -400, 110, 0), P("#3E2723"))
    if aberta: c.drawPath(caminho([(-100, -390), (-20, -360), (-20, -10), (-100, 0)]), P(cor)); brilho(c, 40, -200, 200, "#FFF5D6", 200)
    else: c.drawRect(R(-100, -390, 100, 0), P(cor)); c.drawCircle(70, -190, 12, P("#F4D03F"))
    c.restore()

# ================= NATUREZA =================
@obj("arvore")
def arvore(c, x, y, s=1, t=0, cor="#27AE60", **k):
    _st(c, x, y, s)
    c.drawRect(R(-28, -260, 28, 0), P("#7B4F2C"))
    sw = math.sin(t * 1.5) * 6
    for dx, dy, r in ((-90, -300, 110), (90, -300, 110), (0, -400, 140), (-40, -250, 100), (60, -250, 100)):
        c.drawCircle(dx + sw, dy, r, P(cor))
    for dx, dy, r in ((-50, -420, 50), (70, -330, 40)): c.drawCircle(dx + sw, dy, r, P(claro(cor, .15)))
    c.restore()

@obj("pinheiro")
def pinheiro(c, x, y, s=1, t=0, cor="#1E8449", neve=False, **k):
    _st(c, x, y, s); c.drawRect(R(-22, -100, 22, 0), P("#6E4B32"))
    for i, (w, yy) in enumerate(((170, -90), (140, -230), (105, -360))):
        c.drawPath(caminho([(-w, yy), (0, yy - 210), (w, yy)]), P(cor))
        if neve: c.drawPath(caminho([(-w * .4, yy - 130), (0, yy - 210), (w * .4, yy - 130)]), P("#FDFEFE"))
    c.restore()

@obj("coqueiro")
def coqueiro(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s)
    tr = skia.Path(); tr.moveTo(0, 0); tr.quadTo(40, -400, -30, -760); c.drawPath(tr, P("#8B5A2B", 34))
    for a in (-160, -120, -70, -25, 20):
        sw = math.sin(t * 2 + a) * 4; lp = skia.Path(); lp.moveTo(-30, -760)
        ex, ey = -30 + math.cos(math.radians(a + sw)) * 260, -760 + math.sin(math.radians(a + sw)) * 260 + 120
        lp.quadTo((-30 + ex) / 2 + 20, min(-760, ey) - 90, ex, ey); c.drawPath(lp, P("#2E8B57", 30))
    for dx in (-45, -15): c.drawCircle(dx, -740, 22, P("#6E4B32"))
    c.restore()

@obj("cacto")
def cacto(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); g = "#27AE60"
    c.drawRoundRect(R(-40, -380, 40, 0), 40, 40, P(g))
    c.drawRoundRect(R(-130, -260, -80, -140), 25, 25, P(g)); c.drawRect(R(-130, -170, -40, -130), P(g))
    c.drawRoundRect(R(80, -320, 130, -200), 25, 25, P(g)); c.drawRect(R(40, -230, 130, -190), P(g))
    c.restore()

@obj("flor")
def flor(c, x, y, s=1, t=0, cor="#E74C3C", **k):
    _st(c, x, y, s); c.drawLine(0, 0, 0, -120, P("#27AE60", 8))
    for i in range(6): a = i * math.pi / 3; c.drawCircle(math.cos(a) * 22, -130 + math.sin(a) * 22, 18, P(cor))
    c.drawCircle(0, -130, 14, P("#F4D03F")); c.restore()

@obj("pedra")
def pedra(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawPath(caminho([(-120, 0), (-100, -80), (-30, -120), (60, -100), (120, -40), (110, 0)]), P("#909497"))
    c.drawPath(caminho([(-30, -120), (60, -100), (20, -60)]), P("#B3B6B7")); c.restore()

@obj("arbusto")
def arbusto(c, x, y, s=1, t=0, cor="#229954", **k):
    _st(c, x, y, s)
    for dx, r in ((-70, 60), (0, 85), (70, 60)): c.drawCircle(dx, -r * .8, r, P(cor))
    c.restore()

# ================= ANIMAIS E SERES =================
@obj("cachorro")
def cachorro(c, x, y, s=1, t=0, cor="#C68642", **k):
    _st(c, x, y, s); ab = math.sin(t * 14) * 12
    c.drawRoundRect(R(-110, -170, 90, -80), 45, 45, P(cor))
    for lx in (-85, -40, 40, 70): c.drawRoundRect(R(lx - 14, -110, lx + 14, 0), 12, 12, P(cor))
    c.drawLine(-100, -150, -150, -210 + ab, P(cor, 18)); c.drawCircle(90, -200, 70, P(cor))
    c.drawOval(R(40, -260, 80, -170), P(escuro(cor, .3))); c.drawCircle(110, -215, 10, P("#111111")); c.drawCircle(152, -190, 13, P("#111111"))
    c.drawArc(R(110, -195, 150, -160), 20, 120, False, P("#111111", 4)); c.restore()

@obj("gato")
def gato(c, x, y, s=1, t=0, cor="#7F8C8D", **k):
    _st(c, x, y, s)
    c.drawOval(R(-90, -150, 80, -20), P(cor)); c.drawCircle(70, -170, 60, P(cor))
    c.drawPath(caminho([(25, -210), (35, -270), (65, -225)]), P(cor)); c.drawPath(caminho([(80, -225), (110, -270), (120, -205)]), P(cor))
    tl = skia.Path(); tl.moveTo(-85, -60); tl.quadTo(-180, -80 + math.sin(t * 3) * 20, -150, -200); c.drawPath(tl, P(cor, 18))
    for ex in (50, 92): c.drawOval(R(ex - 9, -190, ex + 9, -164), P("#27AE60")); c.drawLine(ex, -188, ex, -166, P("#111111", 4))
    c.drawPath(caminho([(64, -152), (78, -152), (71, -144)]), P("#E991A0")); c.restore()

@obj("passaro")
def passaro(c, x, y, s=1, t=0, cor="#2C3E50", **k):
    _st(c, x, y, s); f = math.sin(t * 10) * 18
    gp = skia.Path(); gp.moveTo(-40, 0); gp.quadTo(-20, -24 - f, 0, 0); gp.quadTo(20, -24 - f, 40, 0); c.drawPath(gp, P(cor, 6)); c.restore()

@obj("peixe")
def peixe(c, x, y, s=1, t=0, cor="#F39C12", **k):
    _st(c, x + math.sin(t * 2) * 10, y, s)
    c.drawOval(R(-80, -45, 70, 45), P(cor)); c.drawPath(caminho([(-70, 0), (-130, -45 + math.sin(t * 8) * 8), (-130, 45 + math.sin(t * 8) * 8)]), P(escuro(cor, .1)))
    c.drawCircle(35, -10, 12, P("#FFFFFF")); c.drawCircle(38, -10, 6, P("#111111")); c.restore()

@obj("tubarao")
def tubarao(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); g = "#7F8C8D"
    c.drawOval(R(-260, -80, 240, 80), P(g)); c.drawOval(R(-200, 0, 220, 80), P("#D5DBDB"))
    c.drawPath(caminho([(-40, -70), (20, -200), (60, -70)]), P(g)); c.drawPath(caminho([(-240, 0), (-360, -110), (-330, 0), (-360, 110)]), P(g))
    c.drawCircle(150, -20, 12, P("#111111"))
    for i in range(5): c.drawPath(caminho([(110 + i * 22, 30), (121 + i * 22, 50), (132 + i * 22, 30)]), P("#FFFFFF"))
    c.restore()

@obj("dinossauro")
def dinossauro(c, x, y, s=1, t=0, cor="#27AE60", rugindo=False, **k):
    _st(c, x, y, s); a = math.sin(t * 3) * 4
    c.drawPath(caminho([(-140, -260), (-420, -330 + a * 3), (-130, -180)]), P(cor))          # cauda
    c.drawOval(R(-200, -380, 140, -150), P(cor))
    for lx in (-110, 40): c.drawRoundRect(R(lx - 40, -220, lx + 40, 0), 30, 30, P(escuro(cor, .1))); c.drawOval(R(lx - 55, -30, lx + 55, 5), P(escuro(cor, .2)))
    c.drawRoundRect(R(40, -600, 200, -300), 70, 70, P(cor))
    c.drawRoundRect(R(60, -680, 330, -540), 60, 60, P(cor))
    boca = 40 if rugindo else 8
    c.drawRect(R(180, -570, 330, -570 + boca), P("#7B241C"))
    for i in range(5): c.drawPath(caminho([(200 + i * 26, -570), (213 + i * 26, -550), (226 + i * 26, -570)]), P("#FFFFFF"))
    c.drawCircle(200, -640, 16, P("#FFFFFF")); c.drawCircle(204, -640, 8, P("#111111"))
    c.drawLine(140, -430, 220, -400, P(cor, 22)); c.drawOval(R(-150, -330, 100, -180), P(claro(cor, .2)))
    c.restore()

@obj("robo")
def robo(c, x, y, s=1, t=0, **k):
    _st(c, x, y + abs(math.sin(t * 4)) * -10, s)
    c.drawLine(-30, -150, -30 - math.sin(t * 4) * 20, 0, P("#6B7280", 26)); c.drawLine(30, -150, 30 + math.sin(t * 4) * 20, 0, P("#6B7280", 26))
    c.drawRoundRect(R(-80, -330, 80, -140), 24, 24, P("#9CA3AF")); c.drawRoundRect(R(-45, -290, 45, -200), 12, 12, P("#374151"))
    c.drawCircle(0, -245, 18, P(C("#22D3EE", int(150 + 100 * math.sin(t * 6)))))
    c.drawLine(-80, -300, -120, -200 + math.sin(t * 4) * 30, P("#6B7280", 20)); c.drawLine(80, -300, 120, -200 - math.sin(t * 4) * 30, P("#6B7280", 20))
    c.drawRoundRect(R(-70, -460, 70, -350), 30, 30, P("#D1D5DB")); c.drawRoundRect(R(-50, -430, 50, -385), 20, 20, P("#111827"))
    for ex in (-22, 22): c.drawCircle(ex, -408, 10, P("#F472B6"))
    c.drawLine(0, -460, 0, -500, P("#6B7280", 6)); c.drawCircle(0, -505, 10, P("#F87171")); c.restore()

@obj("alien")
def alien(c, x, y, s=1, t=0, cor="#82E0AA", **k):
    _st(c, x, y, s)
    c.drawLine(-25, -150, -35, 0, P(cor, 24)); c.drawLine(25, -150, 35, 0, P(cor, 24))
    c.drawRoundRect(R(-60, -320, 60, -140), 40, 40, P(cor))
    c.drawLine(-60, -290, -120, -200 + math.sin(t * 5) * 20, P(cor, 18)); c.drawLine(60, -290, 120, -200, P(cor, 18))
    c.drawOval(R(-130, -560, 130, -300), P(cor))
    for ex in (-55, 55): c.drawOval(R(ex - 42, -470, ex + 42, -400), P("#111111")); c.drawCircle(ex - 12, -448, 10, P("#FFFFFF"))
    for lx in (-50, 50): c.drawLine(lx, -545, lx * 1.6, -640, P(cor, 8)); c.drawCircle(lx * 1.6, -645, 14, P("#F4D03F"))
    c.restore()

@obj("vaca")
def vaca(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s)
    c.drawRoundRect(R(-170, -260, 130, -90), 60, 60, P("#FDFEFE"))
    for sx, sy, r in ((-90, -200, 40), (30, -150, 35), (-20, -230, 25)): c.drawCircle(sx, sy, r, P("#1C1C1C"))
    for lx in (-140, -90, 60, 100): c.drawRect(R(lx - 14, -110, lx + 14, 0), P("#FDFEFE"))
    c.drawRoundRect(R(100, -330, 230, -190), 50, 50, P("#FDFEFE")); c.drawRoundRect(R(150, -250, 250, -180), 35, 35, P("#F5B7B1"))
    c.drawCircle(150, -275, 10, P("#111111")); c.drawLine(120, -330, 100, -370, P("#D5D8DC", 10)); c.restore()

# ================= OBJETOS DO DIA A DIA =================
@obj("celular")
def celular(c, x, y, s=1, t=0, tela="#3498DB", **k):
    _st(c, x, y, s); c.drawRoundRect(R(-70, -130, 70, 130), 22, 22, P("#1C1C1C")); c.drawRoundRect(R(-60, -110, 60, 115), 10, 10, P(tela))
    for i in range(3): c.drawRoundRect(R(-45, -85 + i * 45, 45, -55 + i * 45), 8, 8, P(C("#FFFFFF", 120)))
    c.restore()

@obj("notebook")
def notebook(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawRoundRect(R(-180, -260, 180, -30), 14, 14, P("#2C3E50")); c.drawRect(R(-160, -240, 160, -50), P("#5DADE2"))
    c.drawPath(caminho([(-220, -30), (220, -30), (240, 0), (-240, 0)]), P("#95A5A6")); c.restore()

@obj("tv")
def tv(c, x, y, s=1, t=0, tela="#2E86C1", **k):
    _st(c, x, y, s); c.drawRoundRect(R(-260, -330, 260, -40), 16, 16, P("#1C1C1C")); c.drawRect(R(-240, -310, 240, -60), P(tela))
    c.drawRect(R(-20, -40, 20, 0), P("#1C1C1C")); c.drawRect(R(-90, -10, 90, 0), P("#1C1C1C")); c.restore()

@obj("relogio")
def relogio(c, x, y, s=1, t=0, velocidade=1, **k):
    _st(c, x, y, s); c.drawCircle(0, 0, 100, P("#FFFFFF")); c.drawCircle(0, 0, 100, P("#2B2B2B", 12))
    for i in range(12): a = i * math.pi / 6; c.drawLine(math.sin(a) * 78, -math.cos(a) * 78, math.sin(a) * 88, -math.cos(a) * 88, P("#2B2B2B", 6))
    am = t * velocidade * math.pi / 2; ah = am / 12 + 1.2
    c.drawLine(0, 0, math.sin(ah) * 48, -math.cos(ah) * 48, P("#2B2B2B", 10)); c.drawLine(0, 0, math.sin(am) * 72, -math.cos(am) * 72, P("#C0392B", 6))
    c.drawCircle(0, 0, 9, P("#2B2B2B")); c.restore()

@obj("ampulheta")
def ampulheta(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); k_ = (t * .2) % 1
    c.drawRect(R(-90, -200, 90, -180), P("#7B4F2C")); c.drawRect(R(-90, 180, 90, 200), P("#7B4F2C"))
    c.drawPath(caminho([(-70, -180), (70, -180), (8, 0), (70, 180), (-70, 180), (-8, 0)]), P(C("#D6EAF8", 200)))
    c.drawPath(caminho([(-60 * (1 - k_), -170 + 160 * k_), (60 * (1 - k_), -170 + 160 * k_), (0, -5)]), P("#F0B27A"))
    c.drawPath(caminho([(-60, 175), (60, 175), (0, 175 - 150 * k_)]), P("#F0B27A")); c.drawLine(0, 0, 0, 170, P("#F0B27A", 3)); c.restore()

@obj("dinheiro")
def dinheiro(c, x, y, s=1, t=0, rot=0, **k):
    _st(c, x, y, s, rot); c.drawRoundRect(R(-130, -60, 130, 60), 10, 10, P("#58D68D")); c.drawRoundRect(R(-115, -45, 115, 45), 6, 6, P("#239B56", 4))
    c.drawCircle(0, 0, 32, P("#82E0AA")); texto(c, "$", 0, 22, 56, "#1D8348", 0); c.restore()

@obj("moeda")
def moeda(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); w = abs(math.cos(t * 4)) * 70 + 10
    c.drawOval(R(-w, -70, w, 70), P("#F4C430")); c.drawOval(R(-w * .75, -52, w * .75, 52), P("#D4AC0D", 5)); c.restore()

@obj("saco_dinheiro")
def saco_dinheiro(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawCircle(0, -150, 150, P("#C9A15A")); c.drawPath(caminho([(-50, -290), (50, -290), (80, -360), (-80, -360)]), P("#C9A15A"))
    c.drawLine(-60, -290, 60, -290, P("#7B4F2C", 14)); texto(c, "$", 0, -95, 170, "#6E4B32", 0); c.restore()

@obj("maleta")
def maleta(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawRoundRect(R(-60, -230, 60, -180), 20, 20, P("#3E2723", 16)); c.drawRoundRect(R(-170, -190, 170, 0), 20, 20, P("#5D4037"))
    c.drawRect(R(-170, -120, 170, -100), P("#3E2723")); c.drawRect(R(-25, -130, 25, -90), P("#F4C430")); c.restore()

@obj("livro")
def livro(c, x, y, s=1, t=0, cor="#C0392B", **k):
    _st(c, x, y, s); c.drawRoundRect(R(-110, -150, 110, 150), 10, 10, P(cor)); c.drawRect(R(-110, -150, -80, 150), P(escuro(cor, .25)))
    c.drawRect(R(-50, -80, 80, -50), P("#F4D03F")); c.restore()

@obj("trofeu")
def trofeu(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); g = "#F4C430"
    c.drawRect(R(-90, -40, 90, 0), P("#7B4F2C")); c.drawRect(R(-20, -140, 20, -40), P(g))
    pa = skia.Path(); pa.moveTo(-110, -360); pa.lineTo(110, -360); pa.quadTo(110, -150, 0, -140); pa.quadTo(-110, -150, -110, -360); c.drawPath(pa, P(g))
    for lado in (-1, 1): c.drawArc(R(lado * 110 - 50, -340, lado * 110 + 50, -230), 0, 360, False, P(g, 16))
    _estrela(c, 0, -270, 40, "#FFFFFF"); c.restore()

@obj("presente")
def presente(c, x, y, s=1, t=0, cor="#8E44AD", **k):
    _st(c, x, y, s); c.drawRect(R(-120, -200, 120, 0), P(cor)); c.drawRect(R(-140, -250, 140, -190), P(claro(cor, .1)))
    c.drawRect(R(-18, -250, 18, 0), P("#F4D03F")); c.drawOval(R(-80, -310, 0, -250), P("#F4D03F", 14)); c.drawOval(R(0, -310, 80, -250), P("#F4D03F", 14)); c.restore()

@obj("bolo")
def bolo(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawRoundRect(R(-170, -180, 170, 0), 20, 20, P("#F5CBA7")); c.drawRoundRect(R(-170, -190, 170, -140), 25, 25, P("#F1948A"))
    for i in range(3):
        cx = -60 + i * 60; c.drawRect(R(cx - 9, -280, cx + 9, -190), P("#85C1E9"))
        c.drawOval(R(cx - 12, -320 + math.sin(t * 15 + i) * 3, cx + 12, -280), P("#F39C12"))
    c.restore()

@obj("cadeira")
def cadeira(c, x, y, s=1, t=0, cor="#A0522D", **k):
    _st(c, x, y, s); c.drawRect(R(-110, -190, 110, -160), P(cor))
    for lx in (-100, 90): c.drawRect(R(lx, -165, lx + 12, 0), P(escuro(cor, .2)))
    c.drawRect(R(-110, -420, -85, -160), P(escuro(cor, .2))); c.restore()

@obj("mesa")
def mesa(c, x, y, s=1, t=0, cor="#A0522D", **k):
    _st(c, x, y, s); c.drawRect(R(-260, -330, 260, -300), P(cor))
    for lx in (-240, 220): c.drawRect(R(lx, -305, lx + 20, 0), P(escuro(cor, .2)))
    c.restore()

@obj("sofa")
def sofa(c, x, y, s=1, t=0, cor="#5D6D7E", **k):
    _st(c, x, y, s); c.drawRoundRect(R(-300, -380, 300, -150), 40, 40, P(escuro(cor, .15))); c.drawRoundRect(R(-320, -220, 320, -40), 30, 30, P(cor))
    for lx in (-330, 260): c.drawRoundRect(R(lx, -280, lx + 70, -40), 30, 30, P(escuro(cor, .1)))
    c.drawRect(R(-280, -40, -260, 0), P("#3E2723")); c.drawRect(R(260, -40, 280, 0), P("#3E2723")); c.restore()

@obj("cama")
def cama(c, x, y, s=1, t=0, cor="#7D3C52", **k):
    _st(c, x, y, s); c.drawRect(R(-300, -360, -270, 0), P("#6E4B32")); c.drawRoundRect(R(-290, -200, 300, -100), 20, 20, P("#E9E4DA"))
    c.drawRoundRect(R(-120, -230, 300, -100), 20, 20, P(cor)); c.drawRoundRect(R(-260, -250, -140, -190), 24, 24, P("#FDFEFE"))
    c.drawRect(R(-300, -110, 310, -40), P("#6E4B32")); c.restore()

@obj("geladeira")
def geladeira(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawRoundRect(R(-130, -560, 130, 0), 20, 20, P("#E5E8E8")); c.drawLine(-130, -360, 130, -360, P("#AAB7B8", 6))
    for yy in (-460, -260): c.drawRoundRect(R(90, yy, 104, yy + 80), 6, 6, P("#7F8C8D"))
    c.restore()

@obj("lampada")
def lampada(c, x, y, s=1, t=0, acesa=True, **k):
    _st(c, x, y, s)
    if acesa:
        brilho(c, 0, -20, 220, "#F9E79F", 200)
        for i in range(8): a = i * math.pi / 4; c.drawLine(math.cos(a) * 130, -20 + math.sin(a) * 130, math.cos(a) * 170, -20 + math.sin(a) * 170, P("#F4D03F", 10))
    c.drawCircle(0, -20, 90, P("#F9E79F" if acesa else "#D5DBDB")); c.drawRect(R(-45, 60, 45, 130), P("#95A5A6"))
    for yy in (80, 105): c.drawLine(-45, yy, 45, yy, P("#7F8C8D", 6))
    c.restore()

@obj("frasco")
def frasco(c, x, y, s=1, t=0, cor="#8E44AD", **k):
    _st(c, x, y, s); c.drawRect(R(-25, -260, 25, -180), P(C("#D6EAF8", 220))); c.drawRect(R(-32, -275, 32, -255), P("#7B4F2C"))
    c.drawCircle(0, -100, 100, P(C("#D6EAF8", 220))); c.drawArc(R(-95, -195, 95, -5), 0, 180, True, P(cor))
    for i in range(3): c.drawCircle(-30 + i * 30, -60 - ((t * 60 + i * 40) % 120), 10, P(C("#FFFFFF", 160)))
    c.restore()

@obj("chave")
def chave(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s, -30); c.drawCircle(-90, 0, 55, P("#F4C430", 22)); c.drawRect(R(-40, -12, 150, 12), P("#F4C430"))
    c.drawRect(R(110, 0, 130, 45), P("#F4C430")); c.drawRect(R(70, 0, 90, 35), P("#F4C430")); c.restore()

@obj("cadeado")
def cadeado(c, x, y, s=1, t=0, aberto=False, **k):
    _st(c, x, y, s); c.drawArc(R(-70, -240 - (40 if aberto else 0), 70, -100 - (40 if aberto else 0)), 180, 180, False, P("#95A5A6", 24))
    c.drawRoundRect(R(-110, -170, 110, 0), 24, 24, P("#F4C430")); c.drawCircle(0, -100, 18, P("#7D6608")); c.drawRect(R(-7, -95, 7, -50), P("#7D6608")); c.restore()

@obj("cofre")
def cofre(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawRoundRect(R(-220, -440, 220, 0), 20, 20, P("#566573")); c.drawRoundRect(R(-190, -410, 190, -30), 14, 14, P("#808B96"))
    c.drawCircle(0, -220, 90, P("#2C3E50")); c.drawCircle(0, -220, 90, P("#ABB2B9", 10))
    for i in range(6): a = i * math.pi / 3 + t; c.drawLine(0, -220, math.cos(a) * 75, -220 + math.sin(a) * 75, P("#ABB2B9", 8))
    c.restore()

@obj("pizza")
def pizza(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawPath(caminho([(-120, -150), (120, -150), (0, 120)]), P("#F5CBA7")); c.drawRect(R(-125, -175, 125, -140), P("#D68910"))
    for px, py in ((-40, -100), (40, -90), (0, -20)): c.drawCircle(px, py, 20, P("#C0392B"))
    c.restore()

@obj("hamburguer")
def hamburguer(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawArc(R(-150, -230, 150, -50), 180, 180, True, P("#E59866")); c.drawRect(R(-160, -145, 160, -120), P("#58D68D"))
    c.drawRoundRect(R(-150, -125, 150, -75), 20, 20, P("#6E2C00")); c.drawRect(R(-155, -80, 155, -60), P("#F4D03F")); c.drawRoundRect(R(-150, -65, 150, 0), 25, 25, P("#E59866"))
    c.restore()

@obj("fogueira")
def fogueira(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawLine(-110, -10, 110, -40, P("#6E4B32", 30)); c.drawLine(-110, -40, 110, -10, P("#6E4B32", 30))
    brilho(c, 0, -120, 260, "#F39C12", 120)
    for i, (col, sc) in enumerate((("#E74C3C", 1), ("#F39C12", .7), ("#F9E79F", .4))):
        f = 1 + .12 * math.sin(t * 14 + i); pa = skia.Path(); pa.moveTo(-90 * sc, -30); pa.quadTo(-100 * sc, -200 * sc * f, 0, -330 * sc * f); pa.quadTo(100 * sc, -200 * sc * f, 90 * sc, -30); pa.close()
        c.drawPath(pa, P(col))
    c.restore()

@obj("fogo")
def fogo(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s)
    for i, (col, sc) in enumerate((("#E74C3C", 1), ("#F39C12", .7), ("#F9E79F", .4))):
        f = 1 + .15 * math.sin(t * 14 + i); pa = skia.Path(); pa.moveTo(-90 * sc, 0); pa.quadTo(-110 * sc, -170 * sc * f, 0, -300 * sc * f); pa.quadTo(110 * sc, -170 * sc * f, 90 * sc, 0); pa.close()
        c.drawPath(pa, P(col))
    c.restore()

@obj("bandeira")
def bandeira(c, x, y, s=1, t=0, cor="#C0392B", **k):
    _st(c, x, y, s); c.drawLine(0, 0, 0, -420, P("#5D6D7E", 10))
    pa = skia.Path(); pa.moveTo(0, -420)
    for i in range(9): pa.lineTo(i * 25, -420 + math.sin(t * 5 + i * .7) * 10)
    for i in range(8, -1, -1): pa.lineTo(i * 25, -290 + math.sin(t * 5 + i * .7) * 10)
    pa.close(); c.drawPath(pa, P(cor)); c.restore()

@obj("placa")
def placa(c, x, y, s=1, t=0, texto_placa="PERIGO", cor="#F4D03F", **k):
    _st(c, x, y, s); c.drawRect(R(-12, -300, 12, 0), P("#7F8C8D")); c.drawRoundRect(R(-170, -420, 170, -260), 16, 16, P(cor))
    c.drawRoundRect(R(-170, -420, 170, -260), 16, 16, P("#1C1C1C", 8)); texto(c, texto_placa, 0, -315, 70, "#1C1C1C", 0); c.restore()

@obj("poste")
def poste(c, x, y, s=1, t=0, aceso=False, **k):
    _st(c, x, y, s); c.drawRect(R(-12, -620, 12, 0), P("#34495E")); c.drawLine(0, -610, 90, -610, P("#34495E", 14))
    if aceso: c.drawPath(caminho([(60, -600), (120, -600), (240, 0), (-60, 0)]), P(C("#F9E79F", 50))); brilho(c, 90, -595, 120, "#F9E79F", 200)
    c.drawRoundRect(R(60, -615, 120, -590), 10, 10, P("#F9E79F" if aceso else "#BDC3C7")); c.restore()

@obj("banco_praca")
def banco_praca(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s)
    for yy in (-260, -210): c.drawRoundRect(R(-220, yy, 220, yy + 30), 8, 8, P("#A0522D"))
    c.drawRoundRect(R(-230, -140, 230, -110), 8, 8, P("#A0522D"))
    for lx in (-190, 170): c.drawRect(R(lx, -270, lx + 20, 0), P("#2C3E50"))
    c.restore()

@obj("halter")
def halter(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawRect(R(-120, -12, 120, 12), P("#7F8C8D"))
    for lx in (-130, 90): c.drawRoundRect(R(lx, -55, lx + 40, 55), 10, 10, P("#2C3E50"))
    c.restore()

@obj("computador")
def computador(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawRoundRect(R(-200, -380, 200, -110), 16, 16, P("#1C1C1C")); c.drawRect(R(-182, -362, 182, -128), P("#2E86C1"))
    for i in range(4): c.drawRect(R(-160, -340 + i * 50, -160 + (90 + (i * 53) % 200), -318 + i * 50), P(C("#FFFFFF", 150)))
    c.drawRect(R(-25, -110, 25, -40), P("#1C1C1C")); c.drawRect(R(-110, -45, 110, 0), P("#1C1C1C")); c.restore()

@obj("monitor_cardiaco")
def monitor_cardiaco(c, x, y, s=1, t=0, **k):
    _st(c, x, y, s); c.drawRoundRect(R(-170, -300, 170, -60), 16, 16, P("#1C2833")); c.drawRect(R(-15, -60, 15, 0), P("#5D6D7E"))
    pa = skia.Path(); off = (t * 200) % 340
    pa.moveTo(-150, -180)
    for i in range(30):
        xx = -150 + i * 10; k_ = ((i * 10 + off) % 120)
        yy = -180 - (60 if 50 < k_ < 60 else (-30 if 60 <= k_ < 70 else 0)); pa.lineTo(xx, yy)
    c.drawPath(pa, P("#2ECC71", 5)); c.restore()

# ================= ÍCONES / EFEITOS (centro = x,y) =================
def _estrela(c, x, y, r, cor, pontas=5):
    pts = []
    for i in range(pontas * 2):
        a = -math.pi / 2 + i * math.pi / pontas; rr = r if i % 2 == 0 else r * .45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    c.drawPath(caminho(pts), P(cor))

@obj("estrela")
def estrela(c, x, y, s=1, t=0, cor="#F4D03F", **k):
    _st(c, x, y, s, t * 40); _estrela(c, 0, 0, 80, cor); c.restore()

@obj("coracao")
def coracao(c, x, y, s=1, t=0, cor="#E74C3C", **k):
    b = 1 + .08 * math.sin(t * 8); _st(c, x, y, s * b)
    hp = skia.Path(); hp.moveTo(0, 80); hp.cubicTo(-150, -20, -80, -130, 0, -50); hp.cubicTo(80, -130, 150, -20, 0, 80); c.drawPath(hp, P(cor)); c.restore()

@obj("raio")
def raio(c, x, y, s=1, t=0, cor="#F4D03F", **k):
    _st(c, x, y, s); c.drawPath(caminho([(20, -160), (-70, 20), (0, 20), (-30, 160), (80, -30), (10, -30), (50, -160)]), P(cor))
    c.drawPath(caminho([(20, -160), (-70, 20), (0, 20), (-30, 160), (80, -30), (10, -30), (50, -160)]), P("#1C1C1C", 6)); c.restore()

@obj("interrogacao")
def interrogacao(c, x, y, s=1, t=0, cor="#FFC531", **k):
    texto(c, "?", x, y + 50 * s + math.sin(t * 4) * 8, 150 * s, cor, 10 * s)

@obj("exclamacao")
def exclamacao(c, x, y, s=1, t=0, cor="#FF3B30", **k):
    texto(c, "!", x, y + 50 * s, 150 * s, cor, 10 * s)

@obj("balao_fala")
def balao_fala(c, x, y, s=1, t=0, fala="OI!", pensamento=False, **k):
    f = fonte(64 * s); w = max(f.measureText(fala) + 80 * s, 180 * s); h = 130 * s
    if pensamento:
        for i, r in enumerate((14, 22)): c.drawCircle(x - w * .25 - i * 30 * s, y + h / 2 + 30 * s + i * 34 * s, r * s, P("#FFFFFF"))
        c.drawRoundRect(R(x - w / 2, y - h / 2, x + w / 2, y + h / 2), h / 2, h / 2, P("#FFFFFF"))
    else:
        c.drawPath(caminho([(x - w * .2, y + h / 2 - 5), (x - w * .35, y + h / 2 + 60 * s), (x, y + h / 2 - 5)]), P("#FFFFFF"))
        c.drawRoundRect(R(x - w / 2, y - h / 2, x + w / 2, y + h / 2), 40 * s, 40 * s, P("#FFFFFF"))
    c.drawRoundRect(R(x - w / 2, y - h / 2, x + w / 2, y + h / 2), h / 2 if pensamento else 40 * s, h / 2 if pensamento else 40 * s, P("#1C1C1C", 6 * s))
    texto(c, fala, x, y + 22 * s, 64 * s, "#1C1C1C", 0)

@obj("seta")
def seta(c, x, y, s=1, t=0, cor="#FFC531", angulo=0, **k):
    _st(c, x, y, s, angulo); b = math.sin(t * 6) * 12
    c.drawPath(caminho([(-120 + b, -30), (40 + b, -30), (40 + b, -80), (140 + b, 0), (40 + b, 80), (40 + b, 30), (-120 + b, 30)]), P(cor))
    c.drawPath(caminho([(-120 + b, -30), (40 + b, -30), (40 + b, -80), (140 + b, 0), (40 + b, 80), (40 + b, 30), (-120 + b, 30)]), P("#1C1C1C", 8)); c.restore()

@obj("explosao")
def explosao(c, x, y, s=1, t=0, palavra="POW!", **k):
    _st(c, x, y, s * (1 + .05 * math.sin(t * 20)))
    for r, col in ((260, "#E74C3C"), (200, "#F39C12"), (140, "#F9E79F")):
        pts = [(math.cos(i * math.pi / 9) * (r if i % 2 == 0 else r * .65), math.sin(i * math.pi / 9) * (r if i % 2 == 0 else r * .65)) for i in range(18)]
        c.drawPath(caminho(pts), P(col))
    c.restore(); texto(c, palavra, x, y + 35 * s, 110 * s, "#FFFFFF", 12 * s)

@obj("fumaca")
def fumaca(c, x, y, s=1, t=0, **k):
    for i in range(5):
        k_ = ((t * .5 + i * .2) % 1); c.drawCircle(x + math.sin(i * 3) * 40 * s, y - k_ * 300 * s, (40 + 60 * k_) * s, P(C("#BDC3C7", int(200 * (1 - k_)))))

@obj("brilhos")
def brilhos(c, x, y, s=1, t=0, cor="#F9E79F", **k):
    r = random.Random(3)
    for i in range(10):
        a = r.random() * 6.28; d = r.uniform(60, 220) * s; ph = (t * 2 + r.random()) % 1
        _estrela(c, x + math.cos(a) * d, y + math.sin(a) * d, 26 * s * math.sin(ph * math.pi), cor, 4)

@obj("zzz")
def zzz(c, x, y, s=1, t=0, **k):
    for i in range(3):
        k_ = (t * .6 + i / 3) % 1; texto(c, "Z", x + 40 * i * s + k_ * 30 * s, y - k_ * 200 * s, (50 + 30 * i) * s, C("#FFFFFF", int(255 * (1 - k_))) if False else "#FFFFFF", 6 * s)

@obj("calendario")
def calendario(c, x, y, s=1, t=0, dia="1", mes="JAN", **k):
    _st(c, x, y, s); c.drawRoundRect(R(-150, -170, 150, 170), 20, 20, P("#FFFFFF")); c.drawRoundRect(R(-150, -170, 150, -70), 20, 20, P("#E74C3C"))
    c.drawRect(R(-150, -100, 150, -70), P("#E74C3C")); c.restore()
    texto(c, mes, x, y - 95 * s, 70 * s, "#FFFFFF", 0); texto(c, dia, x, y + 120 * s, 170 * s, "#1C1C1C", 0)

@obj("contador")
def contador(c, x, y, s=1, t=0, valor="00:37", rotulo="", cor="#FF3B30", **k):
    f = fonte(150 * s); w = f.measureText(valor) + 80 * s
    c.drawRoundRect(R(x - w / 2, y - 110 * s, x + w / 2, y + 60 * s + (40 * s if rotulo else 0)), 20 * s, 20 * s, P("#0A0A0A"))
    c.drawRoundRect(R(x - w / 2, y - 110 * s, x + w / 2, y + 60 * s + (40 * s if rotulo else 0)), 20 * s, 20 * s, P(cor, 6 * s))
    texto(c, valor, x, y + 40 * s, 150 * s, cor, 0)
    if rotulo: texto(c, rotulo, x, y + 90 * s, 46 * s, mix(cor, "#FFFFFF", .4), 0)
