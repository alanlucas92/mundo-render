# Gera catalogo.json: a lista de tudo que existe na biblioteca (a IA roteirista só pode usar estes nomes)
import json
from mh import personagem as pg
from mh.cenarios import CEN, DESCRICAO
from mh.objetos import OBJ
from mh.som import SFX, HUMORES
cat = {"cenarios": DESCRICAO, "objetos": sorted(OBJ), "expressoes": pg.EXPRESSOES, "bracos": pg.BRACOS, "pernas": pg.PERNAS,
       "roupas": pg.ROUPAS, "cabelos": sorted(set(pg.CABELOS_M + pg.CABELOS_F)), "peles": pg.PELES,
       "acessorios": ["oculos", "oculos_sol", "bone", "chapeu", "coroa", "capacete", "capacete_obra", "fone", "brinco", "gravata_borboleta", "cachecol"],
       "sfx": SFX, "humores": sorted(HUMORES), "cameras": ["zoom_in", "zoom_out", "zoom_rapido", "tremer", "fixa"],
       "transicoes": ["corte", "flash", "preto"], "anim_ator": ["pular", "tremer", "flutuar", "girar", "sugado", "respirar"],
       "entradas": ["esquerda", "direita", "baixo", "pop"], "anim_objeto": ["flutuar", "pulsar", "pop"]}
json.dump(cat, open("catalogo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("ok")
