/* Acesso grátis ao aplicativo GO de Plantão.
   A primeira página do aplicativo abre livre; da segunda em diante pede nome e e-mail (Kit, formulário 10412033 "Aplicativo GO").
   A ferramenta do dia (mesma lista e ordem da home) abre sempre. Depois do cadastro, o aparelho fica liberado. */
(function () {
  var OK = 'go_app_ok', VISTAS = 'go_app_vistas';
  var FORM = 'https://app.kit.com/forms/10412033/subscriptions';
  var FERR = ['hipotireoidismo-gestacao', 'climaterio', 'colo-do-utero', 'amenorreia', 'calculadora-pre-natal',
    'contracepcao-elegibilidade', 'doppler-fetal', 'massa-anexial', 'risco-trombose-gestacao', 'sangramento-pos-menopausa',
    'biometria-fetal', 'mama-birads'];

  function ler(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function gravar(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  /* Quem chega por um link da newsletter (?acesso=newsletter) já é inscrito: libera na hora. */
  try {
    var q = new URLSearchParams(location.search);
    if (q.get('acesso') === 'newsletter') {
      gravar(OK, String(Date.now()));
      q.delete('acesso');
      var limpo = location.pathname + (q.toString() ? '?' + q.toString() : '') + location.hash;
      history.replaceState(null, '', limpo);
    }
  } catch (e) {}

  if (ler(OK)) return;

  var caminho = location.pathname.replace(/\.html$/, '').replace(/\/$/, '');
  /* Páginas de lista do aplicativo: só leem o link da newsletter, não contam nem pedem cadastro. */
  if (/^\/aplicativo(\/(condutas|prescricoes|orientacoes|ferramentas))?(\/index)?$/.test(caminho)) return;
  var d = new Date(Date.now() - 3 * 3600 * 1000); /* horário de Brasília */
  var dia = Math.floor(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) / 86400000);
  if (caminho === '/aplicativo/ferramentas/' + FERR[dia % FERR.length]) return;

  var vistas = [];
  try { vistas = JSON.parse(ler(VISTAS) || '[]'); } catch (e) {}
  if (vistas.indexOf(caminho) < 0) { vistas.push(caminho); gravar(VISTAS, JSON.stringify(vistas)); }
  if (vistas.length < 2 || vistas[0] === caminho) return;

  var css = '' +
    '.ga-fundo{position:fixed;inset:0;z-index:9999;background:rgba(25,25,25,.72);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);display:flex;align-items:center;justify-content:center;padding:18px}' +
    '.ga-caixa{width:100%;max-width:440px;background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.35);font-family:inherit;color:#3C3C3C}' +
    '.ga-topo{background:linear-gradient(120deg,#2359A6,#4897E1 60%,#CA4187);color:#fff;padding:24px 24px 20px}' +
    '.ga-topo small{display:inline-block;font-size:12px;letter-spacing:2px;text-transform:uppercase;background:rgba(255,255,255,.18);padding:4px 10px;border-radius:99px}' +
    '.ga-topo h2{font-family:Anton,Impact,sans-serif;font-weight:400;text-transform:uppercase;font-size:30px;line-height:1.05;margin:12px 0 6px;color:#fff}' +
    '.ga-topo p{margin:0;font-size:15px;line-height:1.45;opacity:.95}' +
    '.ga-corpo{padding:20px 24px 22px}' +
    '.ga-corpo label{display:block;font-size:14px;margin:10px 0 5px;color:#3C3C3C}' +
    '.ga-corpo input{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:12px 14px;border:1.5px solid #cfd8e6;border-radius:12px;outline:none}' +
    '.ga-corpo input:focus{border-color:#2F86CF}' +
    '.ga-corpo button{width:100%;margin-top:16px;font:inherit;font-weight:700;font-size:16px;color:#fff;background:linear-gradient(90deg,#2359A6,#4897E1);border:0;border-radius:12px;padding:14px;cursor:pointer}' +
    '.ga-corpo button:disabled{opacity:.7}' +
    '.ga-ja{margin:0 0 12px;padding:10px 12px;border-radius:12px;background:#EEF5FC;color:#2359A6;font-size:14px;font-weight:700}' +
    '.ga-lista{margin:0 0 4px;padding:0;list-style:none;font-size:14px}' +
    '.ga-lista li{padding:3px 0 3px 22px;position:relative}' +
    '.ga-lista li:before{content:"";position:absolute;left:4px;top:10px;width:9px;height:9px;border-radius:50%;background:#FFB100}' +
    '.ga-miuda{font-size:12.5px;color:#6b6b6b;margin:12px 0 0;line-height:1.4}' +
    '.ga-erro{display:none;color:#CA4187;font-size:14px;margin:10px 0 0}' +
    '.ga-voltar{display:block;text-align:center;margin-top:12px;font-size:14px;color:#2F86CF}' +
    'html.ga-trava,html.ga-trava body{overflow:hidden}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var fundo = document.createElement('div');
  fundo.className = 'ga-fundo';
  fundo.setAttribute('role', 'dialog');
  fundo.setAttribute('aria-modal', 'true');
  fundo.setAttribute('aria-labelledby', 'ga-tit');
  fundo.innerHTML = '' +
    '<div class="ga-caixa">' +
      '<div class="ga-topo"><small>Grátis</small>' +
        '<h2 id="ga-tit">Acesso livre ao aplicativo GO de Plantão</h2>' +
        '<p>Deixe seu e-mail e libere todas as ferramentas, condutas, prescrições e orientações neste aparelho.</p></div>' +
      '<form class="ga-corpo" id="ga-form" action="' + FORM + '" method="post">' +
        '<p class="ga-ja">Já recebe a newsletter? Use o mesmo e-mail: o acesso libera na hora.</p>' +
        '<ul class="ga-lista"><li>Fluxogramas e ferramentas de conduta</li><li>Modelos de prescrição e orientações à paciente</li><li>A fonte em cada passo</li></ul>' +
        '<label for="ga-nome">Seu primeiro nome</label>' +
        '<input id="ga-nome" name="fields[first_name]" type="text" autocomplete="given-name" required>' +
        '<label for="ga-email">Seu melhor e-mail</label>' +
        '<input id="ga-email" name="email_address" type="email" autocomplete="email" required>' +
        '<button type="submit">Liberar meu acesso</button>' +
        '<p class="ga-erro" id="ga-erro">Não consegui enviar. Confira a internet e tente de novo.</p>' +
        '<p class="ga-miuda">Ao se cadastrar, você passa a receber a newsletter semanal do GO de Plantão. Para sair, é só clicar no link no fim de qualquer e-mail.</p>' +
        '<a class="ga-voltar" href="/">Voltar para a página inicial</a>' +
      '</form>' +
    '</div>';

  function abrir() {
    document.body.appendChild(fundo);
    document.documentElement.classList.add('ga-trava');
    var f = document.getElementById('ga-form');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var b = f.querySelector('button'), erro = document.getElementById('ga-erro');
      b.disabled = true; b.textContent = 'Liberando...'; erro.style.display = 'none';
      fetch(FORM, { method: 'POST', body: new FormData(f), mode: 'no-cors' })
        .then(function () {
          gravar(OK, String(Date.now()));
          try { gtag('event', 'generate_lead', { form: 'aplicativo' }); } catch (_) {}
          fundo.remove();
          document.documentElement.classList.remove('ga-trava');
        })
        .catch(function () {
          b.disabled = false; b.textContent = 'Liberar meu acesso'; erro.style.display = 'block';
        });
    });
    setTimeout(function () { var n = document.getElementById('ga-nome'); if (n) n.focus(); }, 50);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', abrir); else abrir();
})();
