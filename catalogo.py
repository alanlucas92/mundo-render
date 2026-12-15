# Gera o catálogo visual da biblioteca (PDF) — rode: python3 catalogo.py
import skia
from PIL import Image
from mh.base import *
from mh import personagem as pg
from mh.cenarios import CEN
from mh.objetos import OBJ
from mh.capa import capa

def pagina(w, h, fundo="#FFFFFF"):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(C(fundo)); return s, c
def salvar(s, nome): s.makeImageSnapshot().save(f"out/{nome}.png"); return f"out/{nome}.png"
def cabecalho(c, w, titulo, sub=""):
    c.drawRect(R(0, 0, w, 170), P("#1F2937")); texto(c, titulo, w / 2, 105, 80, "#FFC531", 0)
    if sub: texto(c, sub, w / 2, 155, 34, "#D5D8DC", 0)
paginas = []

# 1) capas de exemplo
big = skia.Surface(W, H); bc = big.getCanvas()
s, c = pagina(3 * 560 + 40, 1270, "#111111"); cabecalho(c, 3 * 560 + 40, "CAPAS (MÁX. 4 PALAVRAS)", "Exemplo: história MH-001 — as 3 partes")
heroi = pg.Personagem(nome="h")
exemplos = [("VOCÊ SALTOU NO TEMPO", ["TEMPO"], [], lambda c: (CEN["portal"](c, 1.0), pg.desenhar(c, heroi, 540, 1850, 1.15, "chocado", ("choque", "choque"), t=1, rot=-12))),
            ("NINGUÉM TE RECONHECE", [], ["NINGUÉM"], lambda c: (CEN["rua"](c, 1, noite=True), pg.desenhar(c, heroi, 540, 1850, 1.15, "assustado", ("cabeca", "cabeca"), t=1))),
            ("O PREÇO DO SALTO", [], ["PREÇO"], lambda c: (CEN["holofote"](c, 1), pg.desenhar(c, heroi, 540, 1850, 1.15, "chocado", ("rosto", "baixo"), t=1, idade_extra=.8)))]
for i, (fr, am, vm, fn) in enumerate(exemplos):
    bc.clear(C("#000000")); capa(bc, fr, am, vm, parte=i + 1, fundo=fn)
    c.drawImageRect(big.makeImageSnapshot(), R(20 + i * 560, 200, 20 + i * 560 + 540, 200 + 960), skia.SamplingOptions(skia.FilterMode.kLinear))
paginas.append(salvar(s, "cat_1_capas"))

# 2) personagens aleatórios
cols, cw, ch = 6, 330, 1000
s, c = pagina(cols * cw, 2 * ch + 200, "#DCE6EC"); cabecalho(c, cols * cw, "PERSONAGENS", "Gerados por combinação: pele, cabelo, roupa, idade, corpo, barba e acessórios")
for i in range(12):
    p = pg.aleatorio(seed=100 + i * 13); x = cw / 2 + (i % cols) * cw; y = 200 + ch * (i // cols + 1) - 90
    pg.desenhar(c, p, x, y, .78, "feliz" if i % 3 == 0 else "neutro", t=.5)
    texto(c, f"{p.roupa} · {p.cabelo}", x, y + 60, 30, "#333333", 0)
paginas.append(salvar(s, "cat_2_personagens"))

# 3) expressões
ex = pg.EXPRESSOES; cols = 6; cw, ch = 330, 420
s, c = pagina(cols * cw, 200 + ch * 3, "#F2F4F4"); cabecalho(c, cols * cw, f"EXPRESSÕES ({len(ex)})", "Todas funcionam em qualquer personagem (+ boca falando sincronizada com a voz)")
mod = [pg.Personagem(nome="a"), pg.aleatorio(5, feminino=True, idade="adulto"), pg.aleatorio(8, idade="idoso"), pg.aleatorio(21, idade="crianca")]
for i, e in enumerate(ex):
    x = cw / 2 + (i % cols) * cw; y = 260 + ch * (i // cols) + 1270 * .32
    c.save(); c.clipRect(R(x - cw / 2, 200 + ch * (i // cols), x + cw / 2, 200 + ch * (i // cols) + ch - 40))
    pg.desenhar(c, mod[i % 4], x, y + 840 * .32 + 20 if mod[i % 4].idade != "crianca" else y + 640 * .32, .32 * 1.0 if False else .75, e, t=.6)
    c.restore(); texto(c, e, x, 200 + ch * (i // cols) + ch - 10, 32, "#222222", 0)
paginas.append(salvar(s, "cat_3_expressoes"))

# 4) poses
br = pg.BRACOS; pe = pg.PERNAS; cols = 6; cw, ch = 330, 800
n = len(br) + len(pe); rows = (n + cols - 1) // cols
s, c = pagina(cols * cw, 200 + ch * rows, "#EAF2F8"); cabecalho(c, cols * cw, f"POSES ({len(br)} de braço + {len(pe)} de perna)", "Combináveis entre si — ex.: andar + apontar, sentado + queixo")
heroi2 = pg.aleatorio(77, feminino=False, idade="adulto", roupa="camiseta")
for i, item in enumerate(br + pe):
    x = cw / 2 + (i % cols) * cw; y = 200 + ch * (i // cols + 1) - 70
    if item in br: pg.desenhar(c, heroi2, x, y, .6, "feliz", (item, item) if item not in ("apontar", "queixo", "aceno", "segurar") else ("baixo", item), t=.4, fase=1)
    else:
        if item == "sentado": OBJ["cadeira"](c, x + 10, y, .6)
        pg.desenhar(c, heroi2, x, y, .6, "neutro", ("baixo", "baixo") if item not in ("correr",) else ("correr", "correr"), pernas=item, fase=1, t=.4)
    texto(c, ("braço: " if item in br else "perna: ") + item, x, y + 50, 30, "#222222", 0)
paginas.append(salvar(s, "cat_4_poses"))

paginas.append("out/teste_objetos.png"); paginas.append("out/teste_cenarios.png")
ims = [Image.open(p).convert("RGB") for p in paginas]
ims[0].save("out/Mundo_Hipotetico_Biblioteca.pdf", save_all=True, append_images=ims[1:], resolution=150)
print("ok", paginas)
