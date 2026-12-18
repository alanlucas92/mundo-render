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

## Instalar na VPS (Hostinger, sem terminal)
1. hPanel → **VPS** → **Gerenciar** → **Docker Manager**.
2. **Compose** → **Compose from URL** → cole `https://github.com/alanlucas92/mundo-render`.
3. Nome do projeto: `mundo-render`. Em **Environment variables**, adicione `MH_TOKEN` = uma senha longa.
4. **Deploy**. A primeira vez demora de 5 a 15 min (instala tudo e baixa o Whisper).
5. Teste no navegador: `http://IP_DA_VPS:8090/saude` → `{"fila":0,"ok":true}`.

## Bot do Telegram (dentro do motor)
Variáveis de ambiente no projeto do Docker Manager:
- `MH_TOKEN` — senha da API do motor
- `MH_TELEGRAM_TOKEN` — token do bot (do @BotFather)
- `OPENAI_API_KEY` — chave da OpenAI (a IA que escreve os roteiros)
- `MH_MODELO` (opcional) — modelo da OpenAI, padrão `gpt-4o`

No grupo do Telegram: envie `/start` uma vez (o bot passa a responder só nesse grupo), depois use `/tema`, `/status` e `/ajuda`.
As histórias ficam salvas em `/dados/historias/` (volume do Docker).

## Testar
```bash
TOKEN=sua-senha
curl -H "X-Token: $TOKEN" -F "roteiro=@exemplos/MH-001_parte1_pt.json" -F "audio=@exemplos/narracao_teste_pt.ogg" http://IP_DA_VPS:8090/render
# -> {"job": "abc123..."}
curl -H "X-Token: $TOKEN" http://IP_DA_VPS:8090/status/abc123...
# quando "status": "pronto", baixe pelos links (video.mp4, capa.png, legenda.srt, relatorio.json)
```

## Chamando do n8n (nó HTTP Request)
1. **POST** `http://IP_DA_VPS:8090/render`
   - Header `X-Token`: sua senha (MH_TOKEN)
   - Body **Form-Data**: `roteiro` (texto do JSON) e `audio` (binário que veio do Telegram)
2. **Wait** de 30 s e depois **GET** `http://IP_DA_VPS:8090/status/{{job}}` em loop até `status = pronto`.
3. **GET** `http://IP_DA_VPS:8090/arquivo/{{job}}/video.mp4` e `/capa.png` (Response Format: File) → enviar no Telegram.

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

## Como atualizar (a partir da v9)
Não precisa mais apagar/recriar o projeto na Hostinger.
1. O código novo é publicado no GitHub.
2. No grupo do Telegram, mande `/atualizar`.
3. O motor reinicia, baixa a versão nova e avisa "✅ Atualizado". `/versao` mostra a versão em uso.
- Se tiver vídeo renderizando, ele espera (ou use `/atualizar forcar`).
- Se a versão nova tiver erro, ele mantém a anterior sozinho.
- Só é preciso recriar o projeto na Hostinger se mudar o `Dockerfile` (programas do sistema) — raro.
