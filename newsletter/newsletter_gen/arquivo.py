"""Arquivo das edições da newsletter no site, só para quem tem o link.

Gera, a partir de dados/newsletters/newsletter_AAAA-MM-DD.html:
  - /edicoes.html          lista de todas as edições (mais nova primeiro)
  - /edicoes/AAAA-MM-DD.html  cada edição, igual ao e-mail
As páginas levam noindex (o Google não lista) e não aparecem no menu do site.
O link vai no rodapé de toda newsletter (gerador.py).

Uso: python3 -m newsletter_gen.arquivo   (de dentro de newsletter/)
"""

import html as _html
import re
from pathlib import Path

from config import NEWSLETTERS_DIR

BLOG_ROOT = Path(__file__).resolve().parents[2]
PAGINA = BLOG_ROOT / "edicoes.html"
PASTA = BLOG_ROOT / "edicoes"
URL_ARQUIVO = "https://godeplantao.com.br/edicoes"

# Edições geradas que nunca foram para a lista (teste de 19/12/2026).
FORA_DO_ARQUIVO = {"2026-12-19"}

_RE_SEMANA = re.compile(r"(\d{2}/\d{2}) a (\d{2}/\d{2}/\d{4})")
_RE_DESTAQUE = re.compile(r'<h2 style="margin:0 0 16px;font-size:22px[^"]*">\s*(.*?)\s*</h2>', re.S)

_BARRA = (
    '<div style="background:#1d3f6c;padding:10px 16px;text-align:center;font-family:Arial,Helvetica,sans-serif;">'
    '<a href="/edicoes" style="color:#ffffff;font-size:14px;text-decoration:none;">'
    '&larr; Todas as edições da newsletter</a></div>'
)


def _edicoes():
    itens = []
    for f in sorted(NEWSLETTERS_DIR.glob("newsletter_*.html"), reverse=True):
        data = f.stem.replace("newsletter_", "")
        if data in FORA_DO_ARQUIVO:
            continue
        texto = f.read_text(encoding="utf-8")
        m = _RE_SEMANA.search(texto)
        if not m:
            continue
        d = _RE_DESTAQUE.search(texto)
        destaque = re.sub(r"<[^>]+>", "", d.group(1)).strip() if d else ""
        itens.append({
            "data": data,
            "semana": f"{m.group(1)} a {m.group(2)}",
            "fim": m.group(2),
            "destaque": _html.unescape(destaque),
            "html": texto,
        })
    return itens


def _pagina_edicao(item):
    t = item["html"]
    t = t.replace("<head>", '<head>\n<meta name="robots" content="noindex" />', 1)
    t = re.sub(r"(<body[^>]*>)", r"\1\n" + _BARRA, t, count=1)
    return t


def _card(item):
    return f"""        <article class="article-card">
          <div class="card-body">
            <div class="card-meta">
              <span class="card-category">Newsletter</span>
              <span>{item['fim']}</span>
            </div>
            <h2 class="card-title">Semana de {item['semana']}</h2>
            <p class="card-excerpt">Destaque: {_html.escape(item['destaque'])}</p>
            <div class="card-footer">
              <a class="read-more" href="/edicoes/{item['data']}">Ler a edição →</a>
            </div>
          </div>
        </article>"""


def _pagina_lista(itens):
    cards = "\n".join(_card(i) for i in itens)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Todas as edições da newsletter · Go de Plantão</title>
  <meta name="robots" content="noindex" />
  <link rel="stylesheet" href="/style.css" />
  <link rel="manifest" href="/manifest.webmanifest" />
  <meta name="theme-color" content="#1e1e22" />
  <link rel="icon" href="/icons/favicon-32.png" sizes="32x32" />
  <link rel="icon" href="/icons/favicon-16.png" sizes="16x16" />
  <link rel="apple-touch-icon" href="/icons/apple-touch-icon.png" />
</head>
<body>
  <!-- Gerada por newsletter/newsletter_gen/arquivo.py. Não editar à mão. -->
  <div class="gp-capa">
  <header class="gp-topo">
    <div class="gp-wrap">
      <a class="gp-marca" href="/" aria-label="Go de Plantão, início">
        <img src="/assets/logo-home.png" alt="" width="72" height="35">
        <span><span class="gp-nome">GO DE PLANTÃO</span><span class="gp-assin">Ginecologia &amp; Obstetrícia</span></span>
      </a>
      <nav class="gp-menu" aria-label="Principal">
        <a href="/">Início</a><a href="/#artigos">Artigos</a><a href="/ferramentas/">Ferramentas</a><a class="ativo" href="/newsletter">Newsletter</a><a href="https://med.estrategia.com/concursos/cursos/cursos-de-ginecologia-e-obstetricia" target="_blank" rel="noopener">Cursos</a>
      </nav>
    </div>
  </header>
  <section class="hero">
    <h1>Todas as edições da <span class="g">newsletter</span></h1>
    <p>As {len(itens)} edições da newsletter do GO de Plantão, da mais nova para a mais antiga. Ainda não recebe toda segunda? <a href="/newsletter" style="color:inherit;text-decoration:underline;">Cadastre-se aqui</a>.</p>
  </section>
  </div>
  <div class="container">
    <section class="section">
      <div class="articles-grid" id="edicoes-grid">
{cards}
      </div>
    </section>
  </div>
  <footer class="gp-rodape">
    <div class="gp-wrap">
      <span><img src="/assets/logo-home.png" alt="" width="64" height="31"><b>Go de Plantão</b> · Curadoria do Prof. Carlos Martins · CRM-SP 175773</span>
      <span>Conteúdo educacional em Ginecologia e Obstetrícia</span>
    </div>
  </footer>
</body>
</html>
"""


def atualizar_arquivo():
    itens = _edicoes()
    PASTA.mkdir(exist_ok=True)
    for i in itens:
        (PASTA / f"{i['data']}.html").write_text(_pagina_edicao(i), encoding="utf-8")
    PAGINA.write_text(_pagina_lista(itens), encoding="utf-8")
    print(f"✓ Arquivo da newsletter: {len(itens)} edições em edicoes.html e edicoes/")
    return [f"edicoes/{i['data']}.html" for i in itens]


if __name__ == "__main__":
    atualizar_arquivo()
