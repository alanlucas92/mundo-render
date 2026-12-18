#!/bin/bash
# Inicia o motor e se ATUALIZA sozinho a partir do GitHub.
# - O código fica no volume (/dados/codigo), então não precisa reconstruir o container na Hostinger.
# - Toda vez que o motor reinicia (ex.: comando /atualizar no Telegram), ele baixa a versão mais nova.
# - Se a versão nova tiver erro de sintaxe, volta para a anterior automaticamente.
REPO="${MH_REPO:-https://github.com/alanlucas92/mundo-render.git}"
CODIGO="${MH_CODIGO:-/dados/codigo}"; APP="${MH_APP:-/app}"

atualizar() {
  if [ ! -d "$CODIGO/.git" ]; then
    echo "[atualizar] baixando código pela primeira vez..."
    rm -rf "$CODIGO"; git clone -q --depth 50 "$REPO" "$CODIGO" || { echo "[atualizar] sem GitHub, usando código da imagem"; rm -rf "$CODIGO"; cp -r "$APP" "$CODIGO"; return; }
  fi
  cd "$CODIGO" || return
  [ -d .git ] || { PASTA_APP="$CODIGO"; return; }
  ANTES=$(git rev-parse HEAD)
  if git fetch -q origin main && git reset -q --hard origin/main; then
    # confere se o código novo pelo menos compila; se não, volta
    if ! python -m py_compile servidor.py mh/*.py; then
      echo "[atualizar] código novo com erro, voltando para $ANTES"; git reset -q --hard "$ANTES"
    fi
  else
    echo "[atualizar] não consegui falar com o GitHub, mantendo a versão atual"
  fi
  # só reinstala bibliotecas se o requirements.txt mudou
  NOVO=$(md5sum requirements.txt | cut -d' ' -f1)
  if [ "$NOVO" != "$(cat /dados/.requirements.md5 2>/dev/null)" ] && [ "$NOVO" != "$(md5sum "$APP/requirements.txt" | cut -d' ' -f1)" ]; then
    pip install -q --no-cache-dir -r requirements.txt && echo "$NOVO" > /dados/.requirements.md5
  fi
  export MH_COMMIT=$(git rev-parse --short HEAD) MH_COMMIT_MSG=$(git log -1 --format=%s)
  # última proteção: se mesmo assim não compila (ex.: erro já no primeiro download), usa o código que veio na imagem
  if python -m py_compile servidor.py mh/*.py 2>/dev/null; then PASTA_APP="$CODIGO"
  else PASTA_APP="$APP"; export MH_COMMIT="imagem" MH_COMMIT_MSG="código do GitHub com erro; usando a versão da imagem"; fi
  echo "[atualizar] versão $MH_COMMIT — $MH_COMMIT_MSG"
}

trap 'kill -TERM $PID 2>/dev/null; wait $PID; exit 0' TERM INT
while true; do
  PASTA_APP="$APP"; atualizar
  cd "$PASTA_APP"
  gunicorn -w 1 -k gthread --threads 4 --timeout 120 -b 0.0.0.0:8090 servidor:app &
  PID=$!; wait $PID
  echo "[motor] reiniciando para atualizar..."; sleep 2
done
