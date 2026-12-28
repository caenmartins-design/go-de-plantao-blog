"""Envia a newsletter da semana pelo Kit (kit.com), via API v4.

Uso (a partir da pasta newsletter/):
  python3 -m entrega.kit_sender --rascunho   cria a edição como rascunho no Kit (para conferir e mandar um teste)
  python3 -m entrega.kit_sender --enviar     agenda o envio para todos os inscritos daqui a 5 minutos

A chave fica em newsletter/.env, na linha KIT_API_KEY=... (criada em Kit > Settings > Developer).
Ela nunca é impressa nem gravada em outro lugar.
"""

import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from config import DADOS_DIR, _ler_do_env

API = "https://api.kit.com/v4"
NEWSLETTER_ATUAL = DADOS_DIR / "newsletter_atual.json"
ENVIADAS = DADOS_DIR / "kit_enviadas.json"


def _chave() -> str:
    chave = _ler_do_env("KIT_API_KEY")
    if not chave:
        sys.exit("❌ KIT_API_KEY não encontrada em newsletter/.env")
    return chave


def _corpo(html: str) -> str:
    """Pega só o miolo do <body>: o modelo do Kit põe em volta o rodapé com o link de descadastro."""
    m = re.search(r"<body[^>]*>(.*)</body>", html, re.S | re.I)
    return (m.group(1) if m else html).strip()


def _ja_enviada(semana: str) -> bool:
    if not ENVIADAS.exists():
        return False
    return semana in json.loads(ENVIADAS.read_text())


def _marcar_enviada(semana: str, broadcast_id):
    dados = json.loads(ENVIADAS.read_text()) if ENVIADAS.exists() else {}
    dados[semana] = {"broadcast_id": broadcast_id, "em": datetime.now(timezone.utc).isoformat()}
    ENVIADAS.write_text(json.dumps(dados, ensure_ascii=False, indent=2))


def criar(enviar: bool, quando: str = None) -> int:
    """quando: horário UTC ISO (ex.: 2026-12-28T11:00:00Z) para agendar; sem ele, envia em 5 minutos."""
    if not NEWSLETTER_ATUAL.exists():
        sys.exit("❌ Nenhuma newsletter gerada (dados/newsletter_atual.json não existe).")
    atual = json.loads(NEWSLETTER_ATUAL.read_text())
    semana = atual["semana"]
    if enviar and _ja_enviada(semana):
        print(f"⚠️  A edição {semana} já foi enviada. Nada a fazer.")
        return 0

    arquivo = Path(atual["caminho_html"])
    idade = datetime.now().timestamp() - arquivo.stat().st_mtime
    if enviar and idade > 6 * 3600:
        print(f"⚠️  A última edição gerada ({semana}) foi gerada há mais de 6 horas. Não envio edição velha.")
        return 0
    html = arquivo.read_text(encoding="utf-8")
    artigos = atual.get("artigos") or []
    destaque = next((a for a in artigos if a.get("destaque")), artigos[0] if artigos else {})

    corpo = {
        "subject": f"GO de Plantão | Newsletter ({semana})",
        "preview_text": (destaque.get("titulo_pt") or "As atualizações da semana em Ginecologia e Obstetrícia")[:140],
        "content": _corpo(html),
        "description": f"Newsletter semanal {semana}",
        "public": False,
        "send_at": None,
    }
    if enviar:
        corpo["send_at"] = quando or (datetime.now(timezone.utc) + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")

    r = requests.post(
        f"{API}/broadcasts",
        headers={"X-Kit-Api-Key": _chave(), "Content-Type": "application/json", "Accept": "application/json"},
        json=corpo,
        timeout=60,
    )
    if r.status_code >= 300:
        print(f"❌ Kit respondeu {r.status_code}: {r.text[:500]}")
        return 1

    b = r.json().get("broadcast", {})
    if enviar:
        _marcar_enviada(semana, b.get("id"))
        print(f"✅ Edição {semana} agendada no Kit para {corpo['send_at']} (id {b.get('id')}), para todos os inscritos.")
    else:
        print(f"✅ Rascunho da edição {semana} criado no Kit (id {b.get('id')}). Confira em Send > Broadcasts.")
    return 0


if __name__ == "__main__":
    if "--agendar" in sys.argv:
        # ex.: python3 -m entrega.kit_sender --agendar 2026-12-28T11:00:00Z  (horário UTC; 11:00Z = 8h de Brasília)
        sys.exit(criar(enviar=True, quando=sys.argv[sys.argv.index("--agendar") + 1]))
    if "--enviar" in sys.argv:
        sys.exit(criar(enviar=True))
    elif "--rascunho" in sys.argv:
        sys.exit(criar(enviar=False))
    else:
        print(__doc__)
