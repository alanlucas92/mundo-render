# Bot do Telegram do Mundo Hipotético (roda dentro do motor, sem n8n)
# Fluxo no grupo:
#   /tema            -> IA sugere 3 temas inéditos (botões)
#   [botão do tema]  -> IA escreve as 3 partes em PT -> roteiro aparece no grupo com [Aprovar] [Ajustar] [Descartar]
#   [Ajustar]        -> você responde a mensagem dizendo o que mudar -> IA reescreve
#   [Aprovar]        -> IA adapta para EN e o bot manda 6 pedidos de áudio (Parte 1..3, PT e EN)
#   responder um pedido com o ÁUDIO -> motor renderiza -> vídeo + capa voltam no grupo
# Variáveis de ambiente: MH_TELEGRAM_TOKEN, OPENAI_API_KEY, (opcional) MH_CHAT_ID, MH_MODELO
import html, json, os, re, threading, time, traceback, urllib.request, urllib.parse, urllib.error, uuid
from .validar import corrigir_roteiro, palavras, MIN_PALAVRAS

TOKEN = os.environ.get("MH_TELEGRAM_TOKEN", "")
OPENAI_KEY = os.environ.get("OPENAI_API_KEY", "").strip()   # strip: evita erro se a chave foi colada com espaço ou quebra de linha
MODELO = os.environ.get("MH_MODELO", "gpt-4o")
DADOS = os.environ.get("MH_DADOS", "/dados")
PASTA_HIST = os.path.join(DADOS, "historias")
CONFIG = os.path.join(DADOS, "bot.json")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(PASTA_HIST, exist_ok=True)

# ------------------------------------------------------------------ Telegram
def tg(metodo, **params):
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/{metodo}", data=json.dumps(params).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=70) as r: return json.loads(r.read())

def tg_arquivo(metodo, chat_id, campo, caminho, legenda="", reply_to=None):
    """envia vídeo/foto (multipart)"""
    b = uuid.uuid4().hex; partes = []
    def campo_txt(n, v): partes.append(f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode())
    campo_txt("chat_id", chat_id)
    if legenda: campo_txt("caption", legenda[:1024]); campo_txt("parse_mode", "HTML")
    if reply_to: campo_txt("reply_to_message_id", reply_to)
    nome = os.path.basename(caminho)
    partes.append(f'--{b}\r\nContent-Disposition: form-data; name="{campo}"; filename="{nome}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode())
    partes.append(open(caminho, "rb").read()); partes.append(f"\r\n--{b}--\r\n".encode())
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/{metodo}", data=b"".join(partes),
                                 headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    with urllib.request.urlopen(req, timeout=300) as r: return json.loads(r.read())

def tg_baixar(file_id, destino):
    info = tg("getFile", file_id=file_id)["result"]
    urllib.request.urlretrieve(f"https://api.telegram.org/file/bot{TOKEN}/{info['file_path']}", destino)
    return destino

def msg(chat, texto, botoes=None, responder=False, reply_to=None):
    p = {"chat_id": chat, "text": texto[:4096], "parse_mode": "HTML", "disable_web_page_preview": True}
    if botoes: p["reply_markup"] = {"inline_keyboard": botoes}
    if responder: p["reply_markup"] = {"force_reply": True}
    if reply_to: p["reply_to_message_id"] = reply_to
    return tg("sendMessage", **p)

def esc(s): return html.escape(str(s), quote=False)

# ------------------------------------------------------------------ IA (OpenAI)
def ia(sistema, usuario, max_tokens=16000):
    corpo = {"model": MODELO, "response_format": {"type": "json_object"}, "max_tokens": max_tokens, "temperature": 0.8,
             "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}]}
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=json.dumps(corpo).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {OPENAI_KEY}"})
    # tenta até 4 vezes: quedas de conexão com a OpenAI costumam ser passageiras
    for tentativa in range(4):
        try:
            with urllib.request.urlopen(req, timeout=600) as r: resp = json.loads(r.read()); break
        except urllib.error.HTTPError as e:
            corpo_erro = e.read().decode("utf-8", "ignore")[:300]
            if e.code in (429, 500, 502, 503, 504) and tentativa < 3: time.sleep(5 * (tentativa + 1)); continue
            raise RuntimeError(f"OpenAI respondeu {e.code}: {corpo_erro}")
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            if tentativa < 3: time.sleep(5 * (tentativa + 1)); continue
            raise RuntimeError(f"Sem conexão com a OpenAI depois de 4 tentativas ({e}). Mande /diagnostico")
    return json.loads(resp["choices"][0]["message"]["content"])

def diagnostico(chat):
    # testa cada etapa da conexão com a OpenAI e diz onde falha
    import socket, ssl
    linhas = [f"🔖 Versão: <code>{esc(VERSAO)}</code>"]
    k = OPENAI_KEY or ""
    linhas.append(f"🔑 Chave: {'configurada' if k else 'FALTANDO'}" + (f" (começa com {esc(k[:7])}…, {len(k)} caracteres"
                  + (", ⚠️ tem espaço/quebra de linha" if k != k.strip() or any(c.isspace() for c in k) else "") + ")" if k else ""))
    try:
        ips = sorted({a[4][0] for a in socket.getaddrinfo("api.openai.com", 443)}); linhas.append(f"🌐 DNS ok: {esc(', '.join(ips[:3]))}")
    except Exception as e: linhas.append(f"🌐 DNS falhou: {esc(e)}")
    try:
        t = time.time(); c = socket.create_connection(("api.openai.com", 443), timeout=10)
        tl = ssl.create_default_context().wrap_socket(c, server_hostname="api.openai.com"); tl.close()
        linhas.append(f"🔒 Conexão segura ok ({int((time.time()-t)*1000)} ms)")
    except Exception as e: linhas.append(f"🔒 Conexão segura falhou: <code>{esc(type(e).__name__)}: {esc(e)}</code>")
    try:
        req = urllib.request.Request("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {k.strip()}"})
        with urllib.request.urlopen(req, timeout=20) as r: linhas.append(f"🤖 OpenAI respondeu {r.status} — tudo certo")
    except urllib.error.HTTPError as e:
        linhas.append(f"🤖 OpenAI respondeu {e.code}: <code>{esc(e.read().decode('utf-8','ignore')[:200])}</code>")
    except Exception as e: linhas.append(f"🤖 Pedido falhou: <code>{esc(type(e).__name__)}: {esc(e)}</code>")
    msg(chat, "🩺 <b>Diagnóstico</b>\n" + "\n".join(linhas))

def _prompt_roteirista():
    p = open(os.path.join(RAIZ, "PROMPT_ROTEIRISTA.md"), encoding="utf-8").read()
    cat = open(os.path.join(RAIZ, "catalogo.json"), encoding="utf-8").read()
    return p + "\n\n## catalogo (use SOMENTE estes nomes)\n```json\n" + cat + "\n```"

# ------------------------------------------------------------------ armazenamento
def _cfg():
    try: return json.load(open(CONFIG))
    except Exception: return {}
def _salvar_cfg(c): json.dump(c, open(CONFIG, "w"))
def hist_carregar(hid): return json.load(open(os.path.join(PASTA_HIST, f"{hid}.json"), encoding="utf-8"))
def hist_salvar(h): json.dump(h, open(os.path.join(PASTA_HIST, f"{h['historia']['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def hist_todas():
    out = []
    for f in sorted(os.listdir(PASTA_HIST)):
        if f.endswith(".json"):
            try: out.append(json.load(open(os.path.join(PASTA_HIST, f), encoding="utf-8")))
            except Exception: pass
    return out
def proximo_id():
    nums = [int(m.group(1)) for f in os.listdir(PASTA_HIST) for m in [re.match(r"MH-(\d+)\.json", f)] if m]
    return f"MH-{max(nums + [1]) + 1:03d}"   # MH-001 foi o exemplo
def temas_usados(): return [h["historia"].get("titulo_pt", "") for h in hist_todas()]

# ------------------------------------------------------------------ etapas
def sugerir_temas(chat):
    msg(chat, "💡 Pensando em 3 temas inéditos...")
    r = ia("Você cria ideias de histórias virais no formato 'E se...?' para o canal de animação Mundo Hipotético. "
           "As histórias são contadas em 3 partes com suspense e reviravolta, sempre em segunda pessoa (o espectador é o protagonista). "
           "Cada título começa com 'E se você...' e traz uma situação concreta e impossível de ignorar. Evite política, religião, violência explícita, marcas e pessoas reais. "
           'Responda em JSON: {"temas":[{"titulo":"E se ...?","gancho":"1 frase que mostra a reviravolta"}]} com exatamente 3 temas bem diferentes entre si.',
           "Temas já usados (não repita nem faça parecido):\n" + ("\n".join(temas_usados()) or "(nenhum)"), 800)
    temas = r.get("temas", [])[:3]
    txt = "💡 <b>Escolha o tema de hoje:</b>\n\n" + "\n\n".join(f"<b>{i+1}.</b> {esc(t.get('titulo'))}\n<i>{esc(t.get('gancho',''))}</i>" for i, t in enumerate(temas))
    botoes = [[{"text": f"✅ Tema {i+1}", "callback_data": f"tema|{i}"} for i in range(len(temas))], [{"text": "🔄 Outros temas", "callback_data": "novos"}]]
    msg(chat, txt, botoes)

PLANO_SISTEMA = ("Você é o roteirista-chefe do canal de animação Mundo Hipotético (histórias virais 'E se...?' em 3 partes, narradas em segunda pessoa, "
    "com o espectador como protagonista). Planeje a história com tensão crescente, uma reviravolta forte em cada parte e um final surpreendente. "
    "OBRIGATÓRIO: um PLOT TWIST final na parte 3 que muda o sentido de tudo (o espectador descobre que algo que parecia normal era a chave), "
    "preparado por 2 ou 3 PISTAS sutis espalhadas nas partes 1 e 2 (detalhes que passam despercebidos na primeira vez). "
    "O twist precisa ser surpreendente mas lógico, nunca 'era tudo um sonho'. "
    "Seja concreto (números, horários, lugares, consequências). Responda em JSON:\n"
    '{"historia":{"titulo_pt":"E se você...?","titulo_en":"What if you...?","tema":"...","categoria":"...","resumo":"4 frases com a história completa",'
    '"personagens":"...","cenarios":"...","plot_twist":"a virada final em 1-2 frases","pistas":["pista 1 (parte 1)","pista 2 (parte 2)"]},"humor":"suspense|misterio|epico|alegre|triste",'
    '"elenco":{"nome":{"seed":123,"feminino":false,"idade":"adulto","roupa":"camiseta","cabelo":"curto"}},'
    '"partes":[{"parte":1,"resumo":"o que acontece (5-7 frases, com detalhes concretos)","reviravolta":"...","pistas_nesta_parte":["..."],"gancho_final":"última fala de suspense",'
    '"cta_pt":"...","capa":"ATÉ 4 PALAVRAS","descricao_pt":"legenda do post + 5 hashtags","descricao_en":"post caption + 5 hashtags"}]}')

def _escrever_parte(plano, i, anteriores):
    hid = plano["historia"]["id"]; p = plano["partes"][i]
    contexto = {"historia": plano["historia"], "humor": plano.get("humor", "suspense"), "elenco": plano.get("elenco", {}), "partes_planejadas": plano["partes"]}
    pedido = (f"Escreva o ROTEIRO da PARTE {i+1} de 3 (id {hid}, idioma pt) seguindo este plano:\n{json.dumps(contexto, ensure_ascii=False)}\n\n"
              + (f"Falas das partes anteriores (continue a partir daqui, sem repetir):\n{anteriores}\n\n" if anteriores else "")
              + ("Inclua nas falas, de forma sutil e natural, as pistas_nesta_parte do plano (sem entregar o twist). " if i < 2 else
                 "Esta é a parte final: construa até o PLOT TWIST do plano e revele-o nas últimas 4-6 falas, relembrando rapidamente as pistas para o espectador ligar os pontos. ")
              + f"Use exatamente este elenco no campo elenco. A capa desta parte é: \"{p.get('capa','')}\". "
              "OBRIGATÓRIO: 24 a 30 falas no total, 7 a 14 palavras cada, de 6 a 10 cenas. A última cena traz o gancho e o CTA. "
              "Responda SOMENTE com o ROTEIRO em JSON.")
    rot = ia(_prompt_roteirista(), pedido)
    rot = _garantir_tamanho(rot, hid, i + 1, "pt")
    return rot

def _garantir_tamanho(rot, hid, parte, lang):
    """corrige e, se a narração estiver curta (< 61 s), pede para a IA aumentar (até 2 tentativas)"""
    rot.update({"id": hid, "parte": parte, "total": 3, "idioma": lang}); rot, _ = corrigir_roteiro(rot)
    for _ in range(2):
        n = palavras(rot)
        if n >= MIN_PALAVRAS + 10: break
        try:
            novo = ia(_prompt_roteirista(), f"Este ROTEIRO tem só {n} palavras de narração e precisa ter entre 190 e 230. Acrescente falas e cenas "
                      "(detalhes concretos, mais tensão), mantendo a mesma trama, o mesmo elenco e o mesmo final. Cada fala com 7 a 14 palavras. "
                      "Responda SOMENTE com o ROTEIRO completo em JSON.\n\n" + json.dumps(rot, ensure_ascii=False))
            novo.update({"id": hid, "parte": parte, "total": 3, "idioma": lang}); novo, _ = corrigir_roteiro(novo)
            if palavras(novo) > n: rot = novo
        except Exception: break
    return rot

def escrever_historia(chat, tema_txt):
    hid = proximo_id()
    msg(chat, f"✍️ Escrevendo <b>{hid}</b>: {esc(tema_txt)}\nPrimeiro o plano, depois cada parte. Leva uns 3 minutos...")
    plano = ia(PLANO_SISTEMA, f"Tema escolhido: {tema_txt}\nTemas já usados (não repita): {', '.join(temas_usados()) or '(nenhum)'}", 4000)
    plano.setdefault("historia", {})["id"] = hid
    plano["partes"] = (plano.get("partes") or [])[:3]
    while len(plano["partes"]) < 3: plano["partes"].append({"parte": len(plano["partes"]) + 1, "resumo": "continuação"})
    partes, anteriores = [], ""
    for i in range(3):
        rot = _escrever_parte(plano, i, anteriores)
        anteriores += f"\n[Parte {i+1}] " + " / ".join(f["texto"] for c in rot.get("cenas", []) for f in c["falas"])
        pl = plano["partes"][i]
        partes.append({"parte": i + 1, "resumo": pl.get("resumo", ""), "gancho_final": pl.get("gancho_final", ""), "cta_pt": pl.get("cta_pt", ""),
                       "descricao_pt": pl.get("descricao_pt", ""), "descricao_en": pl.get("descricao_en", ""), "pt": rot})
    h = {"historia": plano["historia"], "plano": plano, "partes": partes, "status": "em_aprovacao"}
    hist_salvar(h)
    mostrar_historia(chat, h)

def _normalizar(h):
    for i, p in enumerate(h.get("partes", [])[:3]):
        p["parte"] = i + 1
        for lg in ("pt", "en"):
            if isinstance(p.get(lg), dict):
                p[lg].update({"id": h["historia"]["id"], "parte": i + 1, "total": 3, "idioma": lg})
                p[lg], _ = corrigir_roteiro(p[lg])
    h["partes"] = h.get("partes", [])[:3]

def _alongar_curtas(h):
    for p in h["partes"]:
        if isinstance(p.get("pt"), dict): p["pt"] = _garantir_tamanho(p["pt"], h["historia"]["id"], p["parte"], "pt")

def texto_falas(rot):
    return "\n".join(f"{i}. {esc(f['texto'])}" for i, f in enumerate((f for c in rot.get("cenas", []) for f in c["falas"]), 1))

def mostrar_historia(chat, h):
    hi = h["historia"]
    twist = f"\n\n🌀 <b>Plot twist:</b> <tg-spoiler>{esc(hi['plot_twist'])}</tg-spoiler>" if hi.get("plot_twist") else ""
    msg(chat, f"📚 <b>{esc(hi['id'])} · {esc(hi.get('titulo_pt',''))}</b>\n{esc(hi.get('resumo',''))}{twist}")
    for p in h["partes"]:
        r = p["pt"]; n = palavras(r); seg = round(n / 2.7)
        alerta = "" if n >= MIN_PALAVRAS else "\n⚠️ <b>Curta demais para monetizar</b>"
        msg(chat, f"🎬 <b>Parte {p['parte']}/3</b> · 🖼️ Capa: <b>{esc(r['capa']['frase'])}</b>\n⏱️ ~{seg}s ({n} palavras){alerta}\n\n"
                  f"{texto_falas(r)}\n\n🎣 <i>{esc(p.get('gancho_final',''))}</i>")
    msg(chat, f"O que fazemos com a <b>{esc(hi['id'])}</b>?", [[{"text": "✅ Aprovar", "callback_data": f"aprovar|{hi['id']}"},
                                                            {"text": "✏️ Ajustar", "callback_data": f"ajustar|{hi['id']}"},
                                                            {"text": "🗑️ Descartar", "callback_data": f"descartar|{hi['id']}"}]])

def ajustar(chat, hid, instrucao):
    h = hist_carregar(hid)
    msg(chat, f"✏️ Reescrevendo <b>{hid}</b>...")
    atual = {"historia": h["historia"], "partes": [{k: v for k, v in p.items() if k != "en"} for p in h["partes"]]}
    novo = ia(_prompt_roteirista(), f"Aqui está a história atual em JSON. Aplique este ajuste pedido pelo dono do canal: \"{instrucao}\"\n"
              "Mantenha o mesmo formato (somente a versão pt). Responda com o JSON completo da história.\n\n" + json.dumps(atual, ensure_ascii=False))
    novo.setdefault("historia", {})["id"] = hid
    if "plano" in h: novo["plano"] = h["plano"]
    _normalizar(novo); _alongar_curtas(novo); novo["status"] = "em_aprovacao"; hist_salvar(novo)
    mostrar_historia(chat, novo)

def aprovar(chat, hid):
    h = hist_carregar(hid)
    msg(chat, f"✅ <b>{hid}</b> aprovada! Adaptando para inglês...")
    for p in h["partes"]:
        try:
            en = ia(_prompt_roteirista(), "Adapte este ROTEIRO para o público americano (inglês natural, não tradução literal). Mantenha exatamente a mesma estrutura "
                    "de cenas, atores, objetos e efeitos; troque só os textos (falas, legendas, amarelo/vermelho, títulos, capa com no máximo 4 palavras, balões). "
                    "O campo idioma deve ser \"en\". Mantenha entre 185 e 215 palavras de narração. Responda SOMENTE com o ROTEIRO em JSON.\n\n" + json.dumps(p["pt"], ensure_ascii=False))
            p["en"] = _garantir_tamanho(en, hid, p["parte"], "en")
        except Exception as e:
            msg(chat, f"⚠️ Não consegui gerar o inglês da parte {p['parte']}: {esc(e)}")
    h["status"] = "aprovada"; hist_salvar(h)
    msg(chat, "🎙️ Agora grave as narrações no CapCut e <b>responda cada mensagem abaixo com o áudio correspondente</b> "
              "(leia as falas na ordem, com uma pausa curta entre elas).")
    for p in h["partes"]:
        for lg, band in (("pt", "🇧🇷 PT"), ("en", "🇺🇸 EN")):
            if isinstance(p.get(lg), dict):
                msg(chat, f"🎙️ <b>{hid} · Parte {p['parte']}/3 · {band}</b>\nResponda ESTA mensagem com o áudio.\n\n{texto_falas(p[lg])}", responder=True)

# ------------------------------------------------------------------ render (ligado ao servidor)
ENFILEIRAR = None    # servidor.py define: função(roteiro_dict, caminho_audio, aviso) -> job

def receber_audio(chat, m, hid, parte, lang):
    h = hist_carregar(hid); p = h["partes"][parte - 1]; rot = p.get(lang)
    if not rot: msg(chat, "⚠️ Não achei esse roteiro.", reply_to=m["message_id"]); return
    arq = m.get("voice") or m.get("audio") or m.get("document") or m.get("video_note")
    destino = os.path.join(DADOS, "tmp_" + uuid.uuid4().hex[:8] + ".ogg"); tg_baixar(arq["file_id"], destino)
    aviso = {"chat": chat, "reply_to": m["message_id"], "hid": hid, "parte": parte, "lang": lang,
             "descricao": p.get(f"descricao_{lang}", "")}
    job, pos = ENFILEIRAR(rot, destino, aviso)
    msg(chat, f"⏳ Renderizando <b>{hid} · Parte {parte}/3 · {lang.upper()}</b> (posição na fila: {pos}). Leva uns 2-3 minutos.", reply_to=m["message_id"])

def entregar(job_dir, aviso, relatorio=None, erro=None):
    """chamado pelo servidor quando o render termina"""
    chat = aviso["chat"]; tag = f"{aviso['hid']} · Parte {aviso['parte']}/3 · {aviso['lang'].upper()}"
    if erro:
        msg(chat, f"❌ Erro ao renderizar <b>{tag}</b>:\n<code>{esc(erro)[:900]}</code>", reply_to=aviso["reply_to"]); return
    r = relatorio
    status = "✅ monetizável" if r.get("monetizavel") else f"⚠️ {esc(r.get('aviso'))}"
    sinc = "palavra a palavra (Whisper)" if r.get("sincronia") == "whisper" else "por pausas"
    tg_arquivo("sendVideo", chat, "video", os.path.join(job_dir, "video.mp4"),
               f"🎬 <b>{tag}</b>\n⏱️ {r.get('duracao')}s · {status}\n🎯 Sincronia: {sinc}", aviso["reply_to"])
    tg_arquivo("sendPhoto", chat, "photo", os.path.join(job_dir, "capa.png"), f"🖼️ Capa · {tag}")
    if aviso.get("descricao"): msg(chat, f"📝 <b>Descrição para o post ({aviso['lang'].upper()}):</b>\n\n{esc(aviso['descricao'])}")
    try:
        h = hist_carregar(aviso["hid"]); h["partes"][aviso["parte"] - 1][f"video_{aviso['lang']}"] = os.path.basename(job_dir); hist_salvar(h)
    except Exception: pass

# ------------------------------------------------------------------ loop principal
AJUDA = ("🤖 <b>Mundo Hipotético</b>\n\n/tema — sugerir 3 temas inéditos\n/status — histórias e áudios pendentes\n/atualizar — baixar a versão nova do motor\n/versao — ver a versão em uso\n/diagnostico — testar a conexão com a IA\n/ajuda — esta mensagem\n\n"
         "Para enviar uma narração, <b>responda</b> a mensagem 🎙️ da parte certa com o áudio.")

def status(chat):
    linhas = []
    for h in hist_todas()[-8:]:
        hi = h["historia"]; pend = []
        for p in h.get("partes", []):
            for lg in ("pt", "en"):
                if p.get(lg) and not p.get(f"video_{lg}"): pend.append(f"P{p['parte']}-{lg.upper()}")
        linhas.append(f"• <b>{esc(hi['id'])}</b> {esc(hi.get('titulo_pt',''))} — {h.get('status','')}" + (f"\n   faltam: {', '.join(pend)}" if pend and h.get('status') == 'aprovada' else ""))
    msg(chat, "📋 <b>Histórias</b>\n" + ("\n".join(linhas) or "nenhuma ainda. Use /tema"))

def tratar(u):
    cfg = _cfg(); permitido = os.environ.get("MH_CHAT_ID") or cfg.get("chat_id")
    if "callback_query" in u:
        q = u["callback_query"]; chat = q["message"]["chat"]["id"]
        if str(chat) != str(permitido): return
        tg("answerCallbackQuery", callback_query_id=q["id"])
        acao, _, arg = q["data"].partition("|")
        if acao == "novos": sugerir_temas(chat)
        elif acao == "tema":
            linhas = re.findall(r"^\s*(\d+)\.\s*(.+)$", q["message"]["text"], re.M)
            escolhido = dict(linhas).get(str(int(arg) + 1), "")
            tg("editMessageReplyMarkup", chat_id=chat, message_id=q["message"]["message_id"], reply_markup={"inline_keyboard": []})
            escrever_historia(chat, escolhido)
        elif acao == "ajustar": msg(chat, f"✏️ Ajuste {arg}: responda ESTA mensagem dizendo o que mudar.", responder=True)
        elif acao == "aprovar":
            tg("editMessageReplyMarkup", chat_id=chat, message_id=q["message"]["message_id"], reply_markup={"inline_keyboard": []}); aprovar(chat, arg)
        elif acao == "descartar":
            h = hist_carregar(arg); h["status"] = "descartada"; hist_salvar(h)
            tg("editMessageReplyMarkup", chat_id=chat, message_id=q["message"]["message_id"], reply_markup={"inline_keyboard": []})
            msg(chat, f"🗑️ {arg} descartada. Use /tema para outra.")
        return
    m = u.get("message") or {}
    if not m: return
    chat = m["chat"]["id"]; txt = (m.get("text") or "").strip()
    if txt.startswith("/start") and not permitido:
        cfg["chat_id"] = chat; _salvar_cfg(cfg); msg(chat, "✅ Grupo registrado! Só vou responder aqui.\n\n" + AJUDA); return
    if str(chat) != str(permitido):
        if txt.startswith("/start"): msg(chat, "Este bot já está ligado a outro grupo.")
        return
    cmd = txt.split("@")[0].split()[0].lower() if txt.startswith("/") else ""
    if cmd in ("/start", "/ajuda", "/help"): msg(chat, AJUDA); return
    if cmd == "/tema": sugerir_temas(chat); return
    if cmd == "/status": status(chat); return
    if cmd == "/diagnostico": diagnostico(chat); return
    if cmd == "/versao": msg(chat, f"🔖 Versão em uso: <code>{esc(VERSAO)}</code>\n{esc(os.environ.get('MH_COMMIT_MSG',''))}"); return
    if cmd == "/atualizar": atualizar(chat, u["update_id"], forcar="forcar" in txt.lower()); return
    rep = m.get("reply_to_message") or {}
    rtxt = rep.get("text") or ""
    tag = re.search(r"(MH-\d+)\s*·\s*Parte\s*(\d)/3\s*·\s*\S*\s*(PT|EN)", rtxt)
    if tag and (m.get("voice") or m.get("audio") or m.get("document") or m.get("video_note")):
        receber_audio(chat, m, tag.group(1), int(tag.group(2)), tag.group(3).lower()); return
    aj = re.search(r"Ajuste (MH-\d+)", rtxt)
    if aj and txt: ajustar(chat, aj.group(1), txt); return

def loop():
    if not TOKEN: return
    try: tg("deleteWebhook")
    except Exception: pass
    offset = None
    while True:
        try:
            r = tg("getUpdates", timeout=50, offset=offset, allowed_updates=["message", "callback_query"])
            for u in r.get("result", []):
                offset = u["update_id"] + 1
                # cada mensagem é tratada em paralelo para o bot não travar enquanto a IA escreve
                threading.Thread(target=_seguro, args=(u,), daemon=True).start()
        except Exception:
            time.sleep(5)

def _seguro(u):
    try: tratar(u)
    except Exception as e:
        try:
            chat = (u.get("message") or u.get("callback_query", {}).get("message") or {}).get("chat", {}).get("id")
            if chat: msg(chat, f"❌ Erro: <code>{esc(type(e).__name__)}: {esc(e)}</code>")
        except Exception: pass
        traceback.print_exc()

def atualizar(chat, update_id, forcar=False):
    # reinicia o servidor; o iniciar.sh baixa o código novo do GitHub antes de subir de novo
    if OCUPADO() and not forcar:
        msg(chat, "⏳ Tem vídeo renderizando agora. Espere terminar ou mande <code>/atualizar forcar</code>."); return
    cfg = _cfg(); cfg["avisar_atualizacao"] = {"chat": chat, "de": VERSAO}; _salvar_cfg(cfg)
    msg(chat, f"🔄 Atualizando (versão atual <code>{esc(VERSAO)}</code>)... volto em ~30 segundos.")
    tg("getUpdates", offset=update_id + 1, timeout=0)   # marca o /atualizar como lido (senão repetiria em loop)
    time.sleep(1)
    import signal
    os.kill(os.getppid(), signal.SIGTERM)                 # encerra o gunicorn; o iniciar.sh atualiza e sobe de novo

def _avisar_atualizado():
    cfg = _cfg(); a = cfg.pop("avisar_atualizacao", None)
    if not a: return
    _salvar_cfg(cfg)
    if a.get("de") == VERSAO: texto = f"✅ Reiniciado. Já estava na versão mais nova (<code>{esc(VERSAO)}</code>)."
    else: texto = f"✅ Atualizado: <code>{esc(a.get('de'))}</code> → <code>{esc(VERSAO)}</code>\n{esc(os.environ.get('MH_COMMIT_MSG',''))}"
    try: msg(a["chat"], texto)
    except Exception: traceback.print_exc()

OCUPADO = lambda: False
VERSAO = "?"

def iniciar(enfileirar, ocupado=None, versao="?"):
    global ENFILEIRAR, OCUPADO, VERSAO
    ENFILEIRAR = enfileirar; VERSAO = versao
    if ocupado: OCUPADO = ocupado
    if TOKEN:
        threading.Thread(target=_avisar_atualizado, daemon=True).start()
        threading.Thread(target=loop, daemon=True).start()
