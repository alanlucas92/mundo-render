# Corrige roteiros gerados pela IA: troca nomes que não existem na biblioteca por valores seguros,
# limita a capa a 4 palavras e conta palavras da narração (mínimo para monetizar).
import re
from . import personagem as pg
from .cenarios import CEN
from .objetos import OBJ
from .som import SFX, HUMORES

CAMERAS = {"zoom_in", "zoom_out", "zoom_rapido", "tremer", "fixa"}
TRANSICOES = {"corte", "flash", "preto"}
ANIM_ATOR = {"", "pular", "tremer", "flutuar", "girar", "sugado", "respirar"}
ENTRADAS = {None, "esquerda", "direita", "baixo", "pop"}
MIN_PALAVRAS = 165

def _lista_ou_valor(v, validos, padrao):
    if isinstance(v, list): return [x if x in validos else padrao for x in v]
    return v if v in validos else padrao

def _bracos(v):
    ok = set(pg.BRACOS)
    if isinstance(v, str): return v if v in ok else "baixo"
    if isinstance(v, list) and v and isinstance(v[0], list):
        return [[a if a in ok else "baixo" for a in (par + ["baixo", "baixo"])[:2]] for par in v]
    if isinstance(v, list): return [a if a in ok else "baixo" for a in (v + ["baixo", "baixo"])[:2]]
    return ["baixo", "baixo"]

def palavras(roteiro):
    return sum(len(f.get("texto", "").split()) for c in roteiro.get("cenas", []) for f in c.get("falas", []))

def corrigir_roteiro(r):
    """corrige um roteiro (uma parte, um idioma). Retorna (roteiro, avisos)."""
    av = []
    r.setdefault("total", 3)
    if r.get("humor") not in HUMORES: r["humor"] = "suspense"
    capa = r.setdefault("capa", {})
    ws = str(capa.get("frase", "MUNDO HIPOTÉTICO")).upper().split()
    if len(ws) > 4: av.append(f"capa cortada para 4 palavras ({' '.join(ws)})"); ws = ws[:4]
    capa["frase"] = " ".join(ws) or "MUNDO HIPOTÉTICO"
    capa["amarelo"] = [w for w in capa.get("amarelo", []) if str(w).upper() in capa["frase"]]
    capa["vermelho"] = [w for w in capa.get("vermelho", []) if str(w).upper() in capa["frase"]]
    elenco = r.setdefault("elenco", {})
    for nome, d in list(elenco.items()):
        if not isinstance(d, dict): elenco[nome] = {}; continue
        if d.get("roupa") not in pg.ROUPAS: d.pop("roupa", None)
        if d.get("cabelo") not in set(pg.CABELOS_M + pg.CABELOS_F): d.pop("cabelo", None)
        if d.get("idade") not in ("crianca", "adulto", "idoso"): d.pop("idade", None)
        if d.get("corpo") not in ("normal", "magro", "forte", "gordo"): d.pop("corpo", None)
        if d.get("barba") not in ("", "barba", "bigode", "cavanhaque"): d.pop("barba", None)
        if d.get("parte_baixo") not in ("bermuda", "calca", "saia"): d.pop("parte_baixo", None)
        if d.get("sapato") not in ("chinelo", "tenis", "sapato", "bota"): d.pop("sapato", None)
        d["acessorios"] = [a for a in d.get("acessorios", []) if a in ("oculos", "oculos_sol", "bone", "chapeu", "coroa", "capacete", "capacete_obra", "fone", "brinco", "gravata_borboleta", "cachecol")]
        for k in list(d):
            if k.startswith("cor") and not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(d[k])): d.pop(k)
            if k == "pele" and not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(d[k])): d.pop(k)
    cenas = [c for c in r.get("cenas", []) if isinstance(c, dict) and c.get("falas")]
    for c in cenas:
        if c.get("cenario") not in CEN: av.append(f"cenário '{c.get('cenario')}' trocado"); c["cenario"] = "cor_solida"
        if c.get("camera") not in CAMERAS: c["camera"] = "zoom_in"
        if c.get("transicao") not in TRANSICOES: c["transicao"] = "corte"
        if not isinstance(c.get("opcoes"), dict): c["opcoes"] = {}
        c["falas"] = [f for f in c["falas"] if isinstance(f, dict) and f.get("texto")]
        for a in c.get("atores", []):
            if a.get("quem") not in elenco: elenco[a.get("quem") or "extra"] = {}; a["quem"] = a.get("quem") or "extra"
            a["expr"] = _lista_ou_valor(a.get("expr", "neutro"), set(pg.EXPRESSOES), "neutro")
            a["bracos"] = _bracos(a.get("bracos", ["baixo", "baixo"]))
            a["pernas"] = _lista_ou_valor(a.get("pernas", "em_pe"), set(pg.PERNAS), "em_pe")
            a["anim"] = _lista_ou_valor(a.get("anim", ""), ANIM_ATOR, "")
            if a.get("entrada") not in ENTRADAS: a.pop("entrada", None)
            for k in ("x", "y", "escala"):
                if k in a and not isinstance(a[k], (int, float)): a.pop(k)
        c["objetos"] = [o for o in c.get("objetos", []) if isinstance(o, dict) and o.get("nome") in OBJ]
        sf = []
        for s in c.get("sfx", []):
            nome = s if isinstance(s, str) else (s or {}).get("nome")
            if nome in SFX: sf.append(s)
        c["sfx"] = sf
        n = len(c["falas"])
        for item in c.get("atores", []) + c["objetos"]:
            if isinstance(item.get("aparece_na_fala"), int) and item["aparece_na_fala"] >= n: item["aparece_na_fala"] = n - 1
        if isinstance(c.get("titulo"), dict) and not c["titulo"].get("texto"): c.pop("titulo")
    r["cenas"] = cenas
    if isinstance(capa.get("cena"), int) and capa["cena"] >= len(cenas): capa["cena"] = 0
    return r, av
