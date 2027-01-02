/* Caixa de descontos do Estratégia MED por lote (jan a mar/2027).
   Fonte: planilha "Projeto Residencia Medica 2027" (versão final, 19/12/2026).
   A caixa troca sozinha na virada de cada lote (horário de Brasília) e some depois de 31/03/2027.
   Para conferir um dia: /?promo=2027-01-05 */
(function () {
  var LOTES = [
    ["2027-01-01", "2027-01-06", "Turma de Janeiro · Lote Relâmpago", 35, 50, true],
    ["2027-01-07", "2027-01-13", "Turma de Janeiro · Lote Especial", 35, 50, true],
    ["2027-01-14", "2027-01-20", "Turma de Janeiro · Lote 1", 30, 45, true],
    ["2027-01-21", "2027-01-27", "Turma de Janeiro · Último lote", 30, 45, true],
    ["2027-01-28", "2027-02-03", "Turma de Fevereiro · Lote Especial", 30, 45, true],
    ["2027-02-04", "2027-02-17", "Turma de Fevereiro · Lote 1", 27, 40, true],
    ["2027-02-18", "2027-03-03", "Turma de Fevereiro · Último lote", 27, 40, true],
    ["2027-03-04", "2027-03-17", "Turma de Março · Lote Especial", 25, 35, true],
    ["2027-03-18", "2027-03-24", "Turma de Março · Lote 1", 25, 35, true],
    ["2027-03-25", "2027-03-31", "Turma de Março · Último lote", 25, 35, false]
  ];
  var GO = "https://med.estrategia.com/concursos/cursos/cursos-de-ginecologia-e-obstetricia";
  var EXT = "https://med.estrategia.com/concurso/extensivo-residencia-medica/";
  var REV = "https://med.estrategia.com/concurso/revalida-exclusive/";

  function hojeBrasilia() {
    var p = new URLSearchParams(location.search).get("promo");
    if (p && /^\d{4}-\d{2}-\d{2}$/.test(p)) return p;
    return new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo" }).format(new Date());
  }
  function dm(iso) { return iso.slice(8, 10) + "/" + iso.slice(5, 7); }
  function diasAte(hoje, fim) {
    return Math.round((Date.parse(fim + "T00:00:00Z") - Date.parse(hoje + "T00:00:00Z")) / 864e5);
  }

  var alvo = document.getElementById("promo-emed");
  if (!alvo) return;
  var hoje = hojeBrasilia(), L = null;
  for (var i = 0; i < LOTES.length; i++) {
    if (hoje >= LOTES[i][0] && hoje <= LOTES[i][1]) { L = LOTES[i]; break; }
  }
  if (!L) return;

  var CUPOM = hoje >= "2027-01-14"; /* cupom GODEPLANTAO fora do ar até 13/01/2027 */
  var falta = diasAte(hoje, L[1]);
  var quando = falta === 0 ? "Último dia deste lote" : falta === 1 ? "Termina amanhã, " + dm(L[1]) : "Até " + dm(L[1]);

  var css = document.createElement("style");
  css.textContent =
    "#promo-emed{padding:28px 0 0}" +
    ".promo{position:relative;background:linear-gradient(135deg,#9a1052,#bf1668 45%,#1d3f6c);color:#fff;border-radius:22px;padding:26px 26px 24px;box-shadow:0 14px 34px rgba(29,63,108,.28);overflow:hidden}" +
    ".promo:after{content:'';position:absolute;right:-60px;top:-60px;width:220px;height:220px;border-radius:50%;background:rgba(255,255,255,.08)}" +
    ".promo .pt{font-size:13px;letter-spacing:1.8px;text-transform:uppercase;opacity:.9}" +
    ".promo .pq{display:inline-block;margin-top:10px;background:#fff;color:#9a1052;border-radius:999px;padding:5px 14px;font-size:14px;font-weight:700}" +
    ".promo h3{font-family:var(--f-display);font-weight:400;font-size:clamp(30px,6vw,46px);line-height:1.05;margin:12px 0 6px;text-transform:uppercase}" +
    ".promo ul{list-style:none;margin:12px 0 16px;padding:0;display:grid;gap:8px;font-size:17px}" +
    ".promo li b{font-size:20px}" +
    ".promo .pc{display:flex;flex-wrap:wrap;align-items:center;gap:10px;background:rgba(255,255,255,.12);border:1.5px dashed rgba(255,255,255,.6);border-radius:14px;padding:12px 14px;margin-bottom:16px}" +
    ".promo .pc code{font-family:var(--f-display);font-size:26px;letter-spacing:1px}" +
    ".promo .pa{display:flex;flex-wrap:wrap;gap:10px;position:relative;z-index:1}" +
    ".promo .pa a,.promo .pc button{display:inline-flex;align-items:center;border-radius:999px;padding:11px 18px;font-size:15px;text-decoration:none;cursor:pointer;border:1.5px solid #fff;font-family:var(--f-body)}" +
    ".promo .pa a.p1{background:#fff;color:#9a1052}" +
    ".promo .pa a.p2,.promo .pc button{background:transparent;color:#fff}" +
    ".promo .pn{font-size:12.5px;opacity:.8;margin-top:12px}";
  document.head.appendChild(css);

  alvo.innerHTML =
    '<div class="wrap"><div class="promo" role="region" aria-label="Descontos do Estratégia MED">' +
    '<div class="pt">Estratégia MED · ' + L[2] + "</div>" +
    '<span class="pq">' + quando + "</span>" +
    "<h3>Até " + L[4] + "% OFF nos cursos</h3>" +
    "<ul>" +
    "<li><b>" + L[3] + "% OFF</b> nos cursos de GO: R+ de GO e TEGO</li>" +
    "<li><b>" + L[4] + "% OFF</b> no Extensivo Residência Médica e no Revalida Exclusive (12 meses ou mais)" + (L[5] ? ", com bônus" : "") + "</li>" +
    (CUPOM ? "<li><b>+10% OFF</b> com o cupom do GO de Plantão</li>" : "") +
    "</ul>" +
    (CUPOM ? '<div class="pc"><span>Cupom</span><code id="promo-cod">GODEPLANTAO</code><button type="button" id="promo-copiar">Copiar cupom</button><span id="promo-msg" aria-live="polite"></span></div>' : "") +
    '<div class="pa">' +
    '<a class="p1" href="' + GO + '" target="_blank" rel="noopener">Cursos de GO →</a>' +
    '<a class="p2" href="' + EXT + '" target="_blank" rel="noopener">Extensivo Residência</a>' +
    '<a class="p2" href="' + REV + '" target="_blank" rel="noopener">Revalida</a>' +
    "</div>" +
    '<div class="pn">Parceria com o Estratégia MED. Condições do site do Estratégia MED.</div>' +
    "</div></div>";

  if (CUPOM) document.getElementById("promo-copiar").addEventListener("click", function () {
    var msg = document.getElementById("promo-msg");
    function ok() { msg.textContent = "Copiado!"; }
    if (navigator.clipboard) navigator.clipboard.writeText("GODEPLANTAO").then(ok, ok); else ok();
    if (window.gtag) gtag("event", "copiar_cupom", { origem: "caixa_lote" });
  });
  Array.prototype.forEach.call(alvo.querySelectorAll(".pa a"), function (a) {
    a.addEventListener("click", function () {
      if (window.gtag) gtag("event", "clique_curso", { origem: "caixa_lote", destino: a.textContent });
    });
  });
})();
