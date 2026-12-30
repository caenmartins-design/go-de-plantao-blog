#!/usr/bin/env python3
"""SEO e visibilidade nas IAs do GO de Plantão.

Roda sozinho no fim do publicar.py e pode ser rodado à mão:  python3 seo.py
Faz, sem mudar o visual do site:
  - em cada artigo, ferramenta, página inicial e página da newsletter: endereço oficial
    (canonical), cartão de compartilhamento (Open Graph) e a ficha para o Google e as IAs
    (JSON-LD: artigo médico com autor, CRM e data; site; organização; autor);
  - nos artigos: a assinatura "Prof. Carlos Martins · CRM-SP 175773" no lugar de "Go de Plantão";
  - sitemap.xml, robots.txt e llms.txt (resumo do site para as IAs).
O bloco fica entre <!-- seo:inicio --> e <!-- seo:fim --> e é refeito a cada vez.
Opção --pular-alterados: não mexe em arquivos com mudanças ainda não salvas no git.
"""

import html
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
SITE = "https://godeplantao.com.br"
IMG = f"{SITE}/assets/og-godeplantao.png"
NOME = "GO de Plantão"
INSTAGRAM = "https://www.instagram.com/godeplantao/"
DESCRICAO = ("Evidência em Ginecologia e Obstetrícia, pronta para o plantão: artigos, diretrizes, "
             "ferramentas interativas de conduta e newsletter semanal para residentes e médicos.")

AUTOR = {
    "@type": "Person",
    "@id": f"{SITE}/#autor",
    "name": "Carlos Martins",
    "honorificPrefix": "Prof.",
    "jobTitle": "Médico e professor de Ginecologia e Obstetrícia",
    "identifier": {"@type": "PropertyValue", "propertyID": "CRM-SP", "value": "175773"},
    "url": f"{SITE}/",
    "sameAs": [INSTAGRAM],
}
ORG = {
    "@type": "Organization",
    "@id": f"{SITE}/#org",
    "name": NOME,
    "url": f"{SITE}/",
    "logo": {"@type": "ImageObject", "url": f"{SITE}/icons/icon-512.png", "width": 512, "height": 512},
    "sameAs": [INSTAGRAM],
    "founder": {"@id": f"{SITE}/#autor"},
}
WEBSITE = {
    "@type": "WebSite",
    "@id": f"{SITE}/#site",
    "name": NOME,
    "url": f"{SITE}/",
    "inLanguage": "pt-BR",
    "description": DESCRICAO,
    "publisher": {"@id": f"{SITE}/#org"},
}
PUBLICO = {"@type": "MedicalAudience", "audienceType": "Clinician"}

INI, FIM = "<!-- seo:inicio -->", "<!-- seo:fim -->"
ASSINA_VELHA = "<span>🏥 Go de Plantão</span>"
ASSINA_NOVA = '<span>✍️ Prof. Carlos Martins · CRM-SP 175773</span>'

# Ferramentas ainda não publicadas ficam de fora (ex.: em construção).
FERRAMENTAS_FORA = set()


def _iso(data_br: str) -> str:
    try:
        return datetime.strptime(data_br, "%d/%m/%Y").strftime("%Y-%m-%d")
    except Exception:
        return datetime.now().strftime("%Y-%m-%d")


def _a(t: str) -> str:
    return html.escape(t or "", quote=True)


def _meta_tag(texto: str, nome: str):
    m = re.search(rf'<meta\s+name="{nome}"\s+content="([^"]*)"', texto)
    return html.unescape(m.group(1)) if m else ""


def _title(texto: str) -> str:
    m = re.search(r"<title>(.*?)</title>", texto, re.S)
    t = html.unescape(m.group(1).strip()) if m else NOME
    return re.sub(r"\s*[—–-]\s*Go de Plantão\s*$", "", t)


def _bloco(url, titulo, desc, tipo_og, ld, extra_og="", canonical=True):
    linhas = [INI]
    if canonical:
        linhas.append(f'  <link rel="canonical" href="{url}" />')
    linhas += [
        f'  <meta property="og:site_name" content="{NOME}" />',
        '  <meta property="og:locale" content="pt_BR" />',
        f'  <meta property="og:type" content="{tipo_og}" />',
        f'  <meta property="og:title" content="{_a(titulo)}" />',
        f'  <meta property="og:description" content="{_a(desc)}" />',
        f'  <meta property="og:url" content="{url}" />',
        f'  <meta property="og:image" content="{IMG}" />',
        '  <meta property="og:image:width" content="1200" />',
        '  <meta property="og:image:height" content="630" />',
        '  <meta name="twitter:card" content="summary_large_image" />',
    ]
    if extra_og:
        linhas.append(extra_og)
    linhas.append('  <script type="application/ld+json">')
    linhas.append(json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False, indent=1)
                  .replace("</", "<\\/"))
    linhas.append("  </script>")
    linhas.append(FIM)
    return "\n".join(linhas)


def _injetar(caminho: Path, bloco: str, trocar_assinatura=False) -> bool:
    t = caminho.read_text(encoding="utf-8")
    novo = re.sub(re.escape(INI) + r".*?" + re.escape(FIM) + r"\n?", "", t, flags=re.S)
    novo = novo.replace("</head>", bloco + "\n</head>", 1)
    if trocar_assinatura:
        novo = novo.replace(ASSINA_VELHA, ASSINA_NOVA)
    if novo != t:
        caminho.write_text(novo, encoding="utf-8")
        return True
    return False


def _alterados():
    r = subprocess.run(["git", "-C", str(BASE), "diff", "--name-only"], capture_output=True, text=True)
    return {str(BASE / l) for l in r.stdout.split()}


def _ferramentas():
    """Páginas do Aplicativo: aplicativo/<seção>/<página>.html (só o que já está no git)."""
    out = []
    for f in sorted((BASE / "aplicativo").glob("*/*.html")):
        if f.name == "index.html" or f.stem in FERRAMENTAS_FORA:
            continue
        r = subprocess.run(["git", "-C", str(BASE), "ls-files", "--error-unmatch", str(f)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            continue
        t = f.read_text(encoding="utf-8")
        out.append({"arquivo": f, "slug": f"{f.parent.name}/{f.stem}", "titulo": _title(t), "desc": _meta_tag(t, "description")})
    return out


def _indices_app():
    """Página de entrada do Aplicativo, as páginas de cada seção e a aba Artigos."""
    pags = [BASE / "aplicativo" / "index.html"] + sorted((BASE / "aplicativo").glob("*/index.html"))
    pags.append(BASE / "artigos" / "index.html")
    return [p for p in pags if p.exists()]


def rodar(pular_alterados=False):
    artigos = json.loads((BASE / "artigos.json").read_text(encoding="utf-8"))
    ferramentas = _ferramentas()
    pular = _alterados() if pular_alterados else set()
    mexidos, pulados = 0, []

    def ok(p):
        if str(p) in pular:
            pulados.append(str(p.relative_to(BASE)))
            return False
        return True

    # Artigos
    for a in artigos:
        p = BASE / "artigos" / f"{a['slug']}.html"
        if not p.exists() or not ok(p):
            continue
        url = f"{SITE}/artigos/{a['slug']}"
        data = _iso(a.get("date", ""))
        ld = [{
            "@type": ["Article", "MedicalWebPage"],
            "@id": f"{url}#artigo",
            "headline": a["title"][:110],
            "name": a["title"],
            "description": a.get("excerpt", ""),
            "url": url,
            "mainEntityOfPage": url,
            "image": IMG,
            "datePublished": data,
            "dateModified": data,
            "inLanguage": "pt-BR",
            "articleSection": a.get("category", ""),
            "keywords": ", ".join(a.get("tags", [])),
            "audience": PUBLICO,
            "author": AUTOR,
            "publisher": {"@id": f"{SITE}/#org"},
            "isPartOf": {"@id": f"{SITE}/#site"},
        }, ORG, WEBSITE, {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": NOME, "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": a.get("category", "Artigos"), "item": f"{SITE}/artigos/"},
                {"@type": "ListItem", "position": 3, "name": a["title"], "item": url},
            ],
        }]
        extra = (f'  <meta property="article:published_time" content="{data}" />\n'
                 f'  <meta property="article:author" content="Prof. Carlos Martins" />\n'
                 f'  <meta property="article:section" content="{_a(a.get("category", ""))}" />')
        bloco = _bloco(url, a["title"], a.get("excerpt", ""), "article", ld, extra)
        mexidos += _injetar(p, bloco, trocar_assinatura=True)

    # Ferramentas
    for f in ferramentas:
        if not ok(f["arquivo"]):
            continue
        url = f"{SITE}/aplicativo/{f['slug']}"
        ld = [{
            "@type": ["MedicalWebPage", "WebApplication"],
            "@id": f"{url}#ferramenta",
            "name": f["titulo"],
            "description": f["desc"],
            "url": url,
            "applicationCategory": "HealthApplication",
            "operatingSystem": "Qualquer navegador",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL"},
            "inLanguage": "pt-BR",
            "audience": PUBLICO,
            "author": AUTOR,
            "publisher": {"@id": f"{SITE}/#org"},
            "isPartOf": {"@id": f"{SITE}/#site"},
        }, ORG, WEBSITE]
        mexidos += _injetar(f["arquivo"], _bloco(url, f["titulo"], f["desc"], "website", ld))

    for idx_f in _indices_app():
        if not ok(idx_f):
            continue
        rel = idx_f.parent.relative_to(BASE).as_posix()
        url = f"{SITE}/{rel}/"
        t = idx_f.read_text(encoding="utf-8")
        ld = [{"@type": "CollectionPage", "@id": f"{url}#pagina", "name": _title(t),
               "description": _meta_tag(t, "description"), "url": url,
               "inLanguage": "pt-BR", "isPartOf": {"@id": f"{SITE}/#site"}, "author": AUTOR}, ORG, WEBSITE]
        mexidos += _injetar(idx_f, _bloco(url, _title(t), _meta_tag(t, "description"), "website", ld))

    # Página inicial
    home = BASE / "index.html"
    if ok(home):
        ld = [WEBSITE, ORG, AUTOR, {
            "@type": "Blog", "@id": f"{SITE}/#blog", "name": NOME, "url": f"{SITE}/",
            "description": DESCRICAO, "inLanguage": "pt-BR", "audience": PUBLICO,
            "author": {"@id": f"{SITE}/#autor"}, "publisher": {"@id": f"{SITE}/#org"},
        }]
        mexidos += _injetar(home, _bloco(f"{SITE}/", f"{NOME}: Ginecologia e Obstetrícia para o plantão",
                                         DESCRICAO, "website", ld))

    # Página da newsletter (já tem canonical)
    nl = BASE / "newsletter.html"
    if nl.exists() and ok(nl):
        t = nl.read_text(encoding="utf-8")
        ld = [{"@type": "WebPage", "@id": f"{SITE}/newsletter#pagina", "name": _title(t),
               "description": _meta_tag(t, "description"), "url": f"{SITE}/newsletter",
               "inLanguage": "pt-BR", "isPartOf": {"@id": f"{SITE}/#site"}, "author": AUTOR}, ORG, WEBSITE]
        mexidos += _injetar(nl, _bloco(f"{SITE}/newsletter", _title(t), _meta_tag(t, "description"),
                                       "website", ld, canonical=False))

    # Arquivo da newsletter: a lista (edicoes.html) e cada edição (edicoes/AAAA-MM-DD.html)
    edicoes = sorted((BASE / "edicoes").glob("[0-9]*.html"), reverse=True)
    ed_idx = BASE / "edicoes.html"
    if ed_idx.exists() and ok(ed_idx):
        mexidos += _injetar(ed_idx, f'{INI}\n  <link rel="canonical" href="{SITE}/edicoes" />\n{FIM}')
    for e in edicoes:
        if ok(e):
            mexidos += _injetar(e, f'{INI}\n  <link rel="canonical" href="{SITE}/edicoes/{e.stem}" />\n{FIM}')

    # sitemap.xml
    hoje = datetime.now().strftime("%Y-%m-%d")
    urls = [(f"{SITE}/", hoje, "1.0"), (f"{SITE}/newsletter", hoje, "0.8")]
    urls += [(f"{SITE}/{p.parent.relative_to(BASE).as_posix()}/", hoje, "0.9") for p in _indices_app()]
    urls += [(f"{SITE}/aplicativo/{f['slug']}", hoje, "0.9") for f in ferramentas]
    urls += [(f"{SITE}/artigos/{a['slug']}", _iso(a.get("date", "")), "0.7") for a in artigos]
    if ed_idx.exists():
        urls.append((f"{SITE}/edicoes", hoje, "0.6"))
    urls += [(f"{SITE}/edicoes/{e.stem}", e.stem, "0.5") for e in edicoes]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f"  <url><loc>{u}</loc><lastmod>{d}</lastmod><priority>{p}</priority></url>" for u, d, p in urls]
    xml.append("</urlset>")
    (BASE / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")

    # robots.txt
    (BASE / "robots.txt").write_text(
        "# GO de Plantão: buscadores e IAs são bem-vindos.\n"
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")

    # llms.txt
    porcat = {}
    for a in artigos:
        porcat.setdefault(a.get("category", "Outros"), []).append(a)
    l = [f"# {NOME}", "",
         f"> {DESCRICAO} Conteúdo gratuito, em português, escrito e revisado pelo Prof. Carlos Martins "
         "(médico, CRM-SP 175773, professor de Ginecologia e Obstetrícia). Cada artigo cita a fonte "
         "(diretriz, ensaio clínico ou documento oficial) e traz o link para o original.", "",
         "Público: residentes e médicos de Ginecologia e Obstetrícia no Brasil. Uso educacional; "
         "não substitui o julgamento clínico nem a consulta às fontes originais.", "",
         f"- Instagram: {INSTAGRAM}",
         f"- Newsletter semanal por e-mail (toda segunda): {SITE}/newsletter", "",
         "## Aplicativo: ferramentas, condutas, modelos de prescrição e orientações à paciente", ""]
    l += [f"- [{f['titulo']}]({SITE}/aplicativo/{f['slug']}): {f['desc']}" for f in ferramentas]
    l += ["", "## Artigos", ""]
    for cat in sorted(porcat, key=lambda c: -len(porcat[c])):
        l += [f"### {cat}", ""]
        l += [f"- [{a['title']}]({SITE}/artigos/{a['slug']}) ({a.get('date', '')}): {a.get('excerpt', '')}"
              for a in porcat[cat]]
        l.append("")
    (BASE / "llms.txt").write_text("\n".join(l), encoding="utf-8")

    print(f"✓ SEO: {mexidos} páginas atualizadas; sitemap com {len(urls)} endereços; robots.txt e llms.txt prontos")
    if pulados:
        print("  Pulados (mudanças não salvas no git): " + ", ".join(pulados))
    return {"paginas": mexidos, "urls": len(urls), "pulados": pulados}


if __name__ == "__main__":
    rodar(pular_alterados="--pular-alterados" in sys.argv)
