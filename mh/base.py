# Utilitários de desenho (skia) usados por todos os módulos da biblioteca
import math, os, random
import skia

W, H, FPS = 1080, 1920, 30
CHAO = 1760          # linha onde os pés dos personagens ficam, por padrão
FONTE = os.environ.get("MH_FONTE", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fontes", "Anton-Regular.ttf"))
_TF = {}

def fonte(tam, arquivo=FONTE):
    if arquivo not in _TF: _TF[arquivo] = skia.Typeface.MakeFromFile(arquivo)
    return skia.Font(_TF[arquivo], tam)

def C(h, a=255):
    """'#RRGGBB' -> cor skia (a = opacidade 0-255)"""
    h = h.lstrip("#"); return skia.ColorSetARGB(int(a), int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def P(cor, traco=0, redondo=True, alpha=None):
    """Paint: preenchido (traco=0) ou contorno com espessura `traco`"""
    p = skia.Paint(AntiAlias=True, Color=cor if not isinstance(cor, str) else C(cor))
    if alpha is not None: p.setAlphaf(alpha)
    if traco:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(traco)
        if redondo: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def R(l, t, r, b): return skia.Rect.MakeLTRB(l, t, r, b)
def lerp(a, b, k): return a + (b - a) * k
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)

def mix(h1, h2, k):
    """mistura duas cores hex (k=0 -> h1, k=1 -> h2)"""
    a = [int(h1.lstrip("#")[i:i+2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip("#")[i:i+2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{int(lerp(x, y, clamp(k))):02x}" for x, y in zip(a, b))
def escuro(h, k=0.2): return mix(h, "#000000", k)
def claro(h, k=0.2): return mix(h, "#FFFFFF", k)

def degrade(c, rect, cores, vertical=True, pos=None):
    p0 = skia.Point(rect.left(), rect.top())
    p1 = skia.Point(rect.left(), rect.bottom()) if vertical else skia.Point(rect.right(), rect.top())
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([p0, p1], [C(x) for x in cores], pos)); c.drawRect(rect, p)

def brilho(c, x, y, r, cor, a=200):
    """mancha de luz radial (cor -> transparente)"""
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, [C(cor, a), C(cor, 0)])); c.drawCircle(x, y, r, p)

def vinheta(c, a=160):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1250, [C("#000000", 0), C("#000000", 0), C("#000000", a)], [0, .55, 1]))
    c.drawRect(R(0, 0, W, H), p)

def caminho(pts, fechar=True):
    """lista de (x,y) -> skia.Path"""
    pa = skia.Path(); pa.moveTo(*pts[0])
    for q in pts[1:]: pa.lineTo(*q)
    if fechar: pa.close()
    return pa

def texto(c, s, x, y, tam=80, cor="#FFFFFF", contorno=10, centro=True, cor_contorno="#000000"):
    f = fonte(tam); w = f.measureText(s); x0 = x - w / 2 if centro else x
    if contorno: c.drawString(s, x0, y, f, P(cor_contorno, contorno))
    c.drawString(s, x0, y, f, P(cor))
    return w

def nuvem(c, x, y, s=1.0, cor="#FFFFFF", a=235):
    for dx, dy, r in ((-60, 10, 45), (-15, -20, 60), (40, 0, 50), (80, 18, 36), (10, 22, 48)):
        c.drawCircle(x + dx * s, y + dy * s, r * s, P(C(cor, a)))

def estrelas(c, t, n=80, seed=7, area=(0, 0, W, 900)):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(area[0], area[2]), rnd.uniform(area[1], area[3])
        c.drawCircle(x, y, rnd.uniform(1.5, 3.5), P(C("#FFFFFF", int(150 + 90 * math.sin(t * 2 + x)))))
