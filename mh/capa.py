# Gerador de capa (thumbnail) para cada parte: máx. 4 palavras, grandes e chamativas
# Uso: capa(c, "VOCÊ VOLTOU NO TEMPO", destaque=["TEMPO"], parte=1, total=3, fundo=lambda c: ...)
import skia
from .base import W, H, C, P, R, fonte, texto, vinheta, clamp

AMARELO, VERMELHO = "#FFC531", "#FF3B30"

def capa(c, frase, destaque=(), destaque_vermelho=(), parte=None, total=3, fundo=None, canal="MUNDO HIPOTÉTICO", t=0.0):
    palavras = frase.upper().split()
    if len(palavras) > 4:
        raise ValueError(f"Capa com {len(palavras)} palavras (máx. 4): {frase}")
    if fundo: fundo(c)
    vinheta(c, 230)
    # faixa escura atrás do texto para leitura
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 280), skia.Point(0, 1080)], [C("#000000", 0), C("#000000", 170), C("#000000", 0)]))
    c.drawRect(R(0, 280, W, 1080), p)
    # 1-2 palavras por linha, fonte enorme que se ajusta à largura
    linhas = [palavras] if len(palavras) <= 2 else [palavras[:2], palavras[2:]]
    y = 640 if len(linhas) == 1 else 560
    for ln in linhas:
        tam = 230
        f = fonte(tam); sp = f.measureText(" ")
        larg = sum(f.measureText(w) for w in ln) + sp * (len(ln) - 1)
        if larg > 980: tam *= 980 / larg; f = fonte(tam); sp = f.measureText(" "); larg = sum(f.measureText(w) for w in ln) + sp * (len(ln) - 1)
        x = W / 2 - larg / 2
        for w in ln:
            cor = VERMELHO if w.strip("?!.,") in [d.upper() for d in destaque_vermelho] else (AMARELO if w.strip("?!.,") in [d.upper() for d in destaque] else "#FFFFFF")
            c.drawString(w, x + 8, y + 12, f, P(C("#000000", 140)))
            c.drawString(w, x, y, f, P("#000000", tam * .16))
            c.drawString(w, x, y, f, P(cor))
            x += f.measureText(w) + sp
        y += tam * 1.02
    if parte:
        selo = f"PARTE {parte}/{total}"; fs = fonte(80); w = fs.measureText(selo) + 70
        c.drawRoundRect(R(W / 2 - w / 2, 110, W / 2 + w / 2, 230), 30, 30, P(VERMELHO))
        c.drawString(selo, W / 2 - fs.measureText(selo) / 2, 200, fs, P("#FFFFFF"))
    if canal: texto(c, canal, W / 2, H - 90, 52, "#FFFFFF", 8)
