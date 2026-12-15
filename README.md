# Mundo Hipotético: motor de vídeos animados

Roteiro (JSON) + sua narração (áudio) → **vídeo 1080x1920 pronto** (cenas animadas, legenda colorida, música, efeitos), **capa** (máx. 4 palavras) e **legenda .srt**.

## Estrutura
```
mh/base.py        utilitários de desenho
mh/personagem.py  gerador de personagens (pele, cabelo, roupa, idade, expressões, poses, boca falando)
mh/objetos.py     79 objetos (OBJ["carro"](c, x, y, s, t))
mh/cenarios.py    38 cenários (CEN["praia"](c, t))
mh/capa.py        capa com até 4 palavras + selo PARTE x/3
mh/som.py         leitura do áudio, sincronia (Whisper ou pausas), 18 efeitos e 5 humores de trilha
mh/motor.py       junta tudo e renderiza
servidor.py       API para o n8n
PROMPT_ROTEIRISTA.md   prompt da IA que escreve os roteiros
catalogo.json     tudo o que a IA pode usar (gere de novo com: python gerar_catalogo_json.py)
exemplos/         roteiro de exemplo + narração de teste
```

## Instalar na VPS (Hostinger)
```bash
# 1. envie a pasta para /docker/mundo-render (ex.: scp -r mundo-render root@SUA_VPS:/docker/)
cd /docker/mundo-render
cp .env.exemplo .env && nano .env          # troque o MH_TOKEN por uma senha longa
export PATH=$PATH:/usr/bin
docker compose up -d --build               # 1ª vez demora (baixa o Whisper)
# o .env precisa ter MH_TOKEN e REDE_N8N (veja o passo a passo)
curl http://127.0.0.1:8090/saude           # deve responder {"ok": true, ...}
```

## Testar
```bash
TOKEN=sua-senha
curl -H "X-Token: $TOKEN" -F "roteiro=@exemplos/MH-001_parte1_pt.json" -F "audio=@exemplos/narracao_teste_pt.ogg" http://127.0.0.1:8090/render
# -> {"job": "abc123..."}
curl -H "X-Token: $TOKEN" http://127.0.0.1:8090/status/abc123...
# quando "status": "pronto", baixe pelos links (video.mp4, capa.png, legenda.srt, relatorio.json)
```

## Chamando do n8n (nó HTTP Request)
1. **POST** `http://mundo-render:8090/render`
   - Header `X-Token`: sua senha (MH_TOKEN)
   - Body **Form-Data**: `roteiro` (texto do JSON) e `audio` (binário que veio do Telegram)
2. **Wait** de 30 s e depois **GET** `http://mundo-render:8090/status/{{job}}` em loop até `status = pronto`.
3. **GET** `http://mundo-render:8090/arquivo/{{job}}/video.mp4` e `/capa.png` (Response Format: File) → enviar no Telegram.

## Atualizar depois
Substitua os arquivos na pasta e rode de novo `docker compose up -d --build`.

## Sua narração
- Grave/gere no CapCut a parte inteira em **um único áudio**, lendo as falas **na ordem** do roteiro, com uma pausa curta entre elas.
- Pode mandar como áudio ou arquivo no Telegram (ogg, mp3, m4a, wav).
- O `relatorio.json` mostra a duração, se passou de 61 s (`monetizavel`) e o tempo de cada fala.

## Editar e criar coisas novas
- Novo cenário: crie uma função em `mh/cenarios.py` com `@cen("nome", "descrição")`.
- Novo objeto: crie em `mh/objetos.py` com `@obj("nome")`.
- Depois rode `python gerar_catalogo_json.py` para a IA passar a usar.
- Ver tudo: `python catalogo.py` gera o PDF do catálogo em `out/`.
