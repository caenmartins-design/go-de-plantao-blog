#!/bin/bash
# Automação semanal da newsletter GO de Plantão, rodando localmente via Claude Code.
#
# Disparada pelo launchd (~/Library/LaunchAgents/br.com.godeplantao.newsletter.plist),
# toda segunda-feira às 08:00. Se o Mac estiver dormindo, roda quando ele acordar.
# Gera a edição e envia para os inscritos pelo Kit (newsletter/entrega/kit_sender.py).
# Desde 2026-12-19 não publica mais no site.
# Para testar manualmente: bash /Users/cae/go-de-plantao-blog/newsletter/automacao_local/rodar.sh

set -euo pipefail

REPO_DIR="/Users/cae/go-de-plantao-blog"
PROMPT_FILE="$REPO_DIR/newsletter/automacao_local/prompt.txt"
# Endereço fixo do Claude Code (não muda quando a extensão do editor é atualizada).
CLAUDE_BIN="/Users/cae/.local/bin/claude"

cd "$REPO_DIR"

echo "=== $(date '+%Y-%m-%d %H:%M:%S') — iniciando automação local da newsletter ==="

# Espera a internet (até 10 minutos): logo depois de acordar, o Mac às vezes ainda não tem rede.
for i in $(seq 1 60); do
  if curl -s -o /dev/null --max-time 5 https://pubmed.ncbi.nlm.nih.gov/; then
    echo "Internet ok."
    break
  fi
  echo "Sem internet ainda (tentativa $i), esperando 10 s..."
  sleep 10
done

# O Mac tem uma ANTHROPIC_API_KEY antiga e inválida no ambiente do sistema (launchctl).
# Sem tirar, o Claude Code tenta usar essa chave e falha ("Invalid API key"), como em 21/12/2026.
unset ANTHROPIC_API_KEY

# Até 3 tentativas: em 28/12/2026 a chamada caiu no começo com "API Error: Stream idle timeout".
# Repetir é seguro: o kit_sender não envia duas vezes a mesma semana.
for tentativa in 1 2 3; do
  if "$CLAUDE_BIN" \
    -p "$(cat "$PROMPT_FILE")" \
    --allowedTools "Bash Read Write Edit Glob Grep" \
    --output-format text < /dev/null; then
    break
  fi
  echo "Tentativa $tentativa falhou."
  [ "$tentativa" -lt 3 ] && { echo "Nova tentativa em 5 min..."; sleep 300; }
done

echo "=== $(date '+%Y-%m-%d %H:%M:%S') — automação finalizada ==="
