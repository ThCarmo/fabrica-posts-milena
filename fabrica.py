# -*- coding: utf-8 -*-
"""Fábrica de Posts da Milena Batistela (@nutrimilenabatistela).

Uso:  python fabrica.py lotes/lote-01.json
      python fabrica.py lotes/lote-01.json --so 03,07   (refaz só esses posts)

Lê o lote (JSON), gera as imagens 1080x1350 de cada slide na identidade visual
dela, grava legenda e roteiro em texto e monta a página de revisão
(saida/<lote>/revisao.html). Só biblioteca padrão do Python; as imagens saem
pelo Edge ou Chrome em modo headless. NADA é postado: a Milena revisa e posta.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
VAULT = AQUI.parent
L, A = 1080, 1350
PERFIL = "@nutrimilenabatistela"

NAVEGADORES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

CHECKLIST = [
    "Conferi a informação técnica (sou eu quem assina)",
    "Sem antes e depois e sem resultado de paciente",
    "Sem promessa de resultado",
    "Meu nome e CRN aparecem no post ou na legenda",
    "Aviso de uso de IA, se o novo Código de Ética já estiver valendo",
]


def navegador():
    for p in NAVEGADORES:
        if os.path.exists(p):
            return p
    sys.exit("Não achei Edge nem Chrome para gerar as imagens.")


def fmt(t):
    """Escapa o texto; *trecho* vira destaque laranja; quebra de linha vira <br>."""
    t = html.escape(t, quote=False)
    t = t.replace("&lt;strong&gt;", "<strong>").replace("&lt;/strong&gt;", "</strong>")
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
    return t.replace("\n", "<br>")


def rodela(cor="#FD6907", gomos=10, traco=3.2):
    """Rodela de laranja em traço fino (a marca dela), em SVG."""
    import math
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" fill="none" '
         f'stroke="{cor}" stroke-width="{traco}" stroke-linecap="round" stroke-linejoin="round">',
         '<circle cx="200" cy="200" r="190"/>', '<circle cx="200" cy="200" r="166"/>']
    for i in range(gomos):
        a0 = 2 * math.pi * i / gomos + 0.07
        a1 = 2 * math.pi * (i + 1) / gomos - 0.07
        am = (a0 + a1) / 2
        cx, cy = 200 + 16 * math.cos(am), 200 + 16 * math.sin(am)
        x0, y0 = 200 + 152 * math.cos(a0), 200 + 152 * math.sin(a0)
        x1, y1 = 200 + 152 * math.cos(a1), 200 + 152 * math.sin(a1)
        p.append(f'<path d="M {cx:.1f} {cy:.1f} L {x0:.1f} {y0:.1f} A 152 152 0 0 1 {x1:.1f} {y1:.1f} Z"/>')
    p.append("</svg>")
    return "".join(p)


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;background:#FDFAF6}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#FDFAF6;color:#42222E;
  font-family:'Nunito Sans','Segoe UI',sans-serif;-webkit-font-smoothing:antialiased;
  padding:118px 96px 150px;display:flex;flex-direction:column;justify-content:center}
.s::before{content:"";position:absolute;inset:0;pointer-events:none;background:
  radial-gradient(760px 620px at 100% 0%,rgba(253,105,7,.13),transparent 68%),
  radial-gradient(680px 560px at 0% 100%,rgba(239,49,103,.09),transparent 68%)}
.s>*{position:relative}
.topo{position:absolute;top:62px;left:96px;right:96px;display:flex;justify-content:space-between;align-items:center;
  font-size:22px;font-weight:800;letter-spacing:.3em;text-transform:uppercase;color:#D95602}
.topo .n{letter-spacing:.12em;color:#7A5A64;font-weight:700}
.pe{position:absolute;bottom:60px;left:96px;right:96px;display:flex;justify-content:space-between;align-items:center;
  font-size:25px;font-weight:700;color:#7A5A64;border-top:2px solid #EFDFD2;padding-top:26px}
.pe .arr{color:#D95602;letter-spacing:.06em}
.deco{position:absolute;pointer-events:none;opacity:.5}
.deco svg{width:100%;height:100%;display:block}
em{font-family:'Fraunces',Georgia,serif;font-style:italic;font-weight:500;color:#FD6907}
h1,h2,.frase{font-family:'Fraunces',Georgia,serif;font-weight:600;line-height:1.08;text-wrap:balance}
/* capa */
.capa{justify-content:flex-end;padding-bottom:230px}
.capa .olho{font-size:26px;font-weight:800;letter-spacing:.3em;text-transform:uppercase;color:#D95602;margin-bottom:34px}
.capa h1{font-size:104px;letter-spacing:-.01em}
.capa h1.m{font-size:88px}.capa h1.p{font-size:76px}
.capa h1 em{font-weight:500}
.capa .sub{margin-top:36px;font-size:38px;line-height:1.4;color:#7A5A64;max-width:780px}
.capa .deco{width:640px;height:640px;top:-150px;right:-190px;opacity:.62}
/* texto */
.texto h2{font-size:68px;margin-bottom:44px}
.texto p{font-size:45px;line-height:1.48;color:#42222E}
.texto p+p{margin-top:30px}
.texto .deco{width:300px;height:300px;bottom:200px;right:-150px;opacity:.3}
/* lista */
.lista h2{font-size:64px;margin-bottom:48px}
.lista ol{list-style:none;display:grid;gap:30px}
.lista li{display:grid;grid-template-columns:76px 1fr;gap:26px;align-items:start;font-size:41px;line-height:1.42}
.lista li b{display:flex;align-items:center;justify-content:center;width:76px;height:76px;border-radius:50%;
  border:2.5px solid #FD6907;color:#D95602;font-family:'Fraunces',serif;font-weight:600;font-size:36px}
.lista li span strong{font-weight:800}
.lista.c li{font-size:37px}.lista.c ol{gap:24px}.lista.c h2{font-size:58px;margin-bottom:38px}
/* mito / verdade */
.mito .selo{align-self:flex-start;font-size:26px;font-weight:800;letter-spacing:.28em;text-transform:uppercase;
  padding:14px 30px;border-radius:999px;margin-bottom:44px}
.mito .selo.mito_{color:#EF3167;border:2.5px solid #EF3167}
.mito .selo.verdade{color:#fff;background:#FD6907;border:2.5px solid #FD6907}
.mito .selo.depende{color:#D95602;border:2.5px solid #D95602}
.mito h2{font-size:70px;margin-bottom:40px}
.mito p{font-size:44px;line-height:1.48}
.mito p+p{margin-top:28px}
/* frase */
.frasebox{align-items:center;text-align:center}
.frasebox .aspas{font-family:'Fraunces',serif;font-size:190px;line-height:.6;color:#FD6907;margin-bottom:26px}
.frasebox .frase{font-size:78px;line-height:1.16}
.frasebox .frase.m{font-size:66px}
.frasebox .ass{margin-top:52px;font-size:26px;font-weight:800;letter-spacing:.3em;text-transform:uppercase;color:#D95602}
.frasebox .deco{width:460px;height:460px;top:130px;right:-310px;opacity:.34}
/* cta */
.cta{align-items:center;text-align:center}
.cta .logo{width:560px;margin-bottom:40px}
.cta h2{font-size:66px;margin-bottom:30px}
.cta p{font-size:38px;line-height:1.5;color:#7A5A64;max-width:800px}
.cta .bot{margin-top:50px;background:#FD6907;color:#fff;font-size:34px;font-weight:800;padding:26px 58px;border-radius:999px}
.cta .crn{margin-top:44px;font-size:24px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:#7A5A64}
"""


def tam(texto, medio, pequeno):
    n = len(re.sub(r"[*\n]", "", texto))
    return " p" if n > pequeno else (" m" if n > medio else "")


def corpo_p(txt):
    return "".join(f"<p>{fmt(p)}</p>" for p in txt.split("\n\n") if p.strip())


def slide_html(s, i, total, post, cfg):
    t = s["tipo"]
    topo = f'<div class="topo"><span>{fmt(post.get("selo_topo", cfg["selo_topo"]))}</span><span class="n">{"" if s["tipo"] == "capa" else f"{i}/{total}"}</span></div>' if total > 1 else \
           f'<div class="topo"><span>{fmt(post.get("selo_topo", cfg["selo_topo"]))}</span><span></span></div>'
    seta = "" if i == total else '<span class="arr">arraste →</span>'
    if post["formato"] == "reel":
        seta = '<span class="arr">assista ▸</span>'
    pe = f'<div class="pe"><span>{PERFIL}</span>{seta}</div>'
    deco = f'<div class="deco">{rodela()}</div>'
    if t == "capa":
        m = (f'<div class="olho">{fmt(s["olho"])}</div>' if s.get("olho") else "") + \
            f'<h1 class="{tam(s["titulo"], 34, 52).strip()}">{fmt(s["titulo"])}</h1>' + \
            (f'<div class="sub">{fmt(s["sub"])}</div>' if s.get("sub") else "")
        cls = "capa"
    elif t == "texto":
        m = (f'<h2>{fmt(s["titulo"])}</h2>' if s.get("titulo") else "") + corpo_p(s["corpo"])
        cls = "texto"
    elif t == "lista":
        itens = "".join(f'<li><b>{k}</b><span>{fmt(x)}</span></li>' for k, x in enumerate(s["itens"], s.get("inicio", 1)))
        m = (f'<h2>{fmt(s["titulo"])}</h2>' if s.get("titulo") else "") + f"<ol>{itens}</ol>"
        cls = "lista" + (" c" if sum(len(x) for x in s["itens"]) > 330 or len(s["itens"]) > 4 else "")
        deco = ""
    elif t == "mito":
        r = s["rotulo"].lower()
        c = {"mito": "mito_", "verdade": "verdade"}.get(r, "depende")
        m = f'<div class="selo {c}">{fmt(s["rotulo"])}</div><h2>{fmt(s["frase"])}</h2>' + corpo_p(s["corpo"])
        cls = "mito"
        deco = ""
    elif t == "frase":
        m = f'<div class="aspas">“</div><div class="frase{tam(s["texto"], 70, 999)}">{fmt(s["texto"])}</div>' + \
            f'<div class="ass">{fmt(s.get("assinatura", "Milena Batistela"))}</div>'
        cls = "frasebox"
    elif t == "cta":
        m = f'<div class="logo">{cfg["logo"]}</div><h2>{fmt(s["titulo"])}</h2><p>{fmt(s["corpo"])}</p>' + \
            (f'<div class="bot">{fmt(s["botao"])}</div>' if s.get("botao") else "") + \
            f'<div class="crn">{fmt(cfg["assinatura"])}</div>'
        cls = "cta"
        deco = ""
    else:
        raise ValueError(f"tipo de slide desconhecido: {t}")
    return ('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>'
            + cfg["fontes"] + CSS + f'</style></head><body><div class="s {cls}">{topo}{deco}{m}{pe}</div></body></html>')


def fotografa(nav, arq_html, arq_png, perfil_tmp):
    cmd = [nav, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
           f"--window-size={L},{A}", f"--user-data-dir={perfil_tmp}", "--virtual-time-budget=1500",
           f"--screenshot={arq_png}", arq_html.as_uri()]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    if not Path(arq_png).exists():
        sys.exit(f"O navegador não gerou {arq_png}")


def texto_legenda(p, cfg):
    return p["legenda"].strip() + "\n\n" + cfg["assinatura"] + "\n\n" + p.get("hashtags", "").strip() + "\n"


def texto_roteiro(p):
    linhas = [f'ROTEIRO DE REEL: {p["titulo"]}', f'Duração alvo: {p.get("duracao", "30 a 40 segundos")}', ""]
    for c in p["roteiro"]:
        linhas += [f'[{c["tempo"]}]', f'FALA: {c["fala"]}', f'NA TELA: {c["tela"]}', ""]
    if p.get("gravacao"):
        linhas += ["COMO GRAVAR: " + p["gravacao"], ""]
    return "\n".join(linhas)


REV_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#FDFAF6;color:#42222E;font-family:'Nunito Sans','Segoe UI',sans-serif;font-size:16px;line-height:1.6;padding:28px 16px 80px}
main{max-width:980px;margin:0 auto}
h1{font-family:'Fraunces',Georgia,serif;font-weight:600;font-size:2.1rem;line-height:1.1}
.intro{color:#7A5A64;margin:10px 0 8px;max-width:70ch}
.resumo{position:sticky;top:0;z-index:5;background:#FDFAF6;border-bottom:1px solid #EFDFD2;padding:12px 0;margin:14px 0 26px;display:flex;gap:14px;align-items:center;flex-wrap:wrap;font-weight:700}
.resumo button,.copiar{font:inherit;font-weight:800;font-size:.85rem;border:none;border-radius:999px;padding:9px 18px;background:#FD6907;color:#fff;cursor:pointer}
.copiar.sec,.resumo button.sec{background:#fff;color:#D95602;border:1px solid #EFDFD2}
.post{background:#fff;border:1px solid #EFDFD2;border-radius:18px;padding:22px;margin-bottom:26px}
.post.ok{border-color:#3f9b5a;box-shadow:0 0 0 2px rgba(63,155,90,.15)}
.post.aj{border-color:#EF3167}
.post.no{opacity:.5}
.cab{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;margin-bottom:4px}
.num{font-family:'Fraunces',serif;font-size:1.6rem;font-weight:600;color:#FD6907}
h2{font-family:'Fraunces',serif;font-weight:600;font-size:1.35rem}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 16px}
.chip{font-size:.68rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;border:1px solid #EFDFD2;border-radius:999px;padding:3px 11px;color:#7A5A64}
.chip.f{color:#D95602;border-color:#FD6907}
.fila{display:flex;gap:12px;overflow-x:auto;padding-bottom:10px;margin-bottom:16px}
.fila a{flex:none}
.fila img{height:420px;width:auto;border-radius:10px;border:1px solid #EFDFD2;display:block}
h3{font-size:.7rem;font-weight:800;letter-spacing:.24em;text-transform:uppercase;color:#D95602;margin:18px 0 8px}
pre{white-space:pre-wrap;font:inherit;background:#F8F2EA;border-radius:12px;padding:14px 16px}
table{width:100%;border-collapse:collapse;font-size:.95rem}
td,th{border:1px solid #EFDFD2;padding:8px 10px;vertical-align:top;text-align:left}
th{background:#F8F2EA;font-size:.7rem;letter-spacing:.14em;text-transform:uppercase}
ul{list-style:none}
.conf li{padding:4px 0;color:#B0304F;font-weight:600}
.conf li::before{content:"⚠ "}
.font li{color:#7A5A64;font-size:.92rem;padding:2px 0}
label.ck{display:flex;gap:9px;align-items:flex-start;padding:4px 0;cursor:pointer}
label.ck input{margin-top:5px;accent-color:#FD6907;width:17px;height:17px}
.dec{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px;align-items:center}
.dec button{font:inherit;font-weight:800;border-radius:999px;padding:9px 20px;border:1px solid #EFDFD2;background:#fff;cursor:pointer;color:#42222E}
.dec button.on.ok{background:#3f9b5a;border-color:#3f9b5a;color:#fff}
.dec button.on.aj{background:#EF3167;border-color:#EF3167;color:#fff}
.dec button.on.no{background:#7A5A64;border-color:#7A5A64;color:#fff}
textarea{width:100%;min-height:70px;margin-top:10px;font:inherit;border:1px solid #EFDFD2;border-radius:12px;padding:10px 12px;background:#FDFAF6}
@media(max-width:600px){.fila img{height:320px}}
"""

REV_JS = """
const LOTE = document.body.dataset.lote, K = 'fabrica-' + LOTE;
let st = JSON.parse(localStorage.getItem(K) || '{}');
const salva = () => { localStorage.setItem(K, JSON.stringify(st)); pinta(); };
function pinta(){
  let ok=0, aj=0, tot=0;
  document.querySelectorAll('.post').forEach(p => {
    const id = p.dataset.id, s = st[id] || {}; tot++;
    p.classList.remove('ok','aj','no'); if (s.dec) p.classList.add(s.dec);
    if (s.dec==='ok') ok++; if (s.dec==='aj') aj++;
    p.querySelectorAll('.dec button').forEach(b => b.classList.toggle('on', b.dataset.d === s.dec));
    p.querySelectorAll('input[type=checkbox]').forEach((c,i) => c.checked = !!(s.ck||[])[i]);
    const t = p.querySelector('textarea'); if (document.activeElement !== t) t.value = s.nota || '';
  });
  document.getElementById('placar').textContent = ok + ' aprovados, ' + aj + ' para ajustar, de ' + tot;
}
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  const p = b.closest('.post');
  if (b.dataset.d){ const id=p.dataset.id; st[id]=st[id]||{}; st[id].dec = st[id].dec===b.dataset.d ? '' : b.dataset.d; salva(); }
  if (b.dataset.copia){ navigator.clipboard.writeText(document.getElementById(b.dataset.copia).textContent); const o=b.textContent; b.textContent='Copiado'; setTimeout(()=>b.textContent=o,1200); }
  if (b.id==='ajustes'){
    let t = 'Ajustes da Milena no ' + LOTE + ':\\n';
    document.querySelectorAll('.post').forEach(p => { const s = st[p.dataset.id]||{};
      if (s.dec==='aj' || s.dec==='no' || s.nota) t += '\\nPost ' + p.dataset.id + ' (' + p.dataset.titulo + '): ' + ({aj:'AJUSTAR',no:'DESCARTAR',ok:'aprovado'}[s.dec]||'sem decisão') + (s.nota ? '. ' + s.nota : '') ; });
    navigator.clipboard.writeText(t); b.textContent='Copiado, cole no Claude'; setTimeout(()=>b.textContent='Copiar meus ajustes para o Claude',1800);
  }
});
document.addEventListener('change', e => { const c=e.target; if (c.type!=='checkbox') return; const p=c.closest('.post'), id=p.dataset.id;
  st[id]=st[id]||{}; st[id].ck=[...p.querySelectorAll('input[type=checkbox]')].map(x=>x.checked); salva(); });
document.addEventListener('input', e => { const t=e.target; if (t.tagName!=='TEXTAREA') return; const id=t.closest('.post').dataset.id;
  st[id]=st[id]||{}; st[id].nota=t.value; localStorage.setItem(K, JSON.stringify(st)); });
pinta();
"""


def revisao(lote, cfg, pasta):
    e = html.escape
    blocos = []
    for p in lote["posts"]:
        pid = p["id"]
        imgs = "".join(f'<a href="post-{pid}/{n}" target="_blank"><img loading="lazy" src="post-{pid}/{n}" alt="slide"></a>'
                       for n in p["_imgs"])
        rot = ""
        if p.get("roteiro"):
            linhas = "".join(f'<tr><td>{e(c["tempo"])}</td><td>{e(c["fala"])}</td><td>{e(c["tela"])}</td></tr>' for c in p["roteiro"])
            rot = (f'<h3>Roteiro ({e(p.get("duracao", "30 a 40 segundos"))})</h3><table><tr><th>Tempo</th><th>Você fala</th><th>Na tela</th></tr>{linhas}</table>'
                   + (f'<p style="margin-top:8px;color:#7A5A64"><b>Como gravar:</b> {e(p["gravacao"])}</p>' if p.get("gravacao") else ""))
        conf = "".join(f"<li>{e(x)}</li>" for x in p.get("conferir", []))
        font = "".join(f"<li>{e(x)}</li>" for x in p.get("fontes", []))
        cks = "".join(f'<label class="ck"><input type="checkbox"><span>{e(x)}</span></label>' for x in CHECKLIST)
        rotulo_img = {"carrossel": "Slides (toque para abrir em tamanho real)", "estatico": "Imagem", "reel": "Capa do Reel"}[p["formato"]]
        blocos.append(f'''
<section class="post" data-id="{pid}" data-titulo="{e(p["titulo"])}">
  <div class="cab"><span class="num">{pid}</span><h2>{e(p["titulo"])}</h2></div>
  <div class="chips"><span class="chip f">{e(p["formato"])}</span><span class="chip">{e(p["pilar"])}</span><span class="chip">{e(p.get("sugestao_data", ""))}</span></div>
  <h3>{rotulo_img}</h3><div class="fila">{imgs}</div>
  {rot}
  <h3>Legenda <button class="copiar sec" data-copia="leg-{pid}">Copiar legenda</button></h3>
  <pre id="leg-{pid}">{e(texto_legenda(p, cfg))}</pre>
  {"<h3>Confira com atenção</h3><ul class='conf'>" + conf + "</ul>" if conf else ""}
  {"<h3>De onde veio a informação</h3><ul class='font'>" + font + "</ul>" if font else ""}
  <h3>Antes de postar</h3>{cks}
  <div class="dec"><button data-d="ok" class="ok">Aprovado</button><button data-d="aj" class="aj">Ajustar</button><button data-d="no" class="no">Descartar</button></div>
  <textarea placeholder="O que mudar neste post? (fica salvo neste aparelho)"></textarea>
</section>''')
    pag = f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Revisão dos posts, {e(lote["lote"])}</title><style>{cfg["fontes"]}{REV_CSS}</style></head><body data-lote="{e(lote["lote"])}"><main>
<h1>Posts para revisar, {e(lote["lote"])}</h1>
<p class="intro">{e(lote.get("nota", ""))}</p>
<p class="intro"><b>Nada aqui foi postado.</b> Leia, marque Aprovado, Ajustar ou Descartar e escreva o que quer mudar. No fim, toque em "Copiar meus ajustes" e cole na conversa com o seu Claude: ele refaz as imagens.</p>
<div class="resumo"><span id="placar"></span><button id="ajustes">Copiar meus ajustes para o Claude</button></div>
{"".join(blocos)}
</main><script>{REV_JS}</script></body></html>'''
    (pasta / "revisao.html").write_text(pag, encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    arq = Path(sys.argv[1])
    if not arq.is_absolute():
        arq = AQUI / arq
    so = None
    if "--so" in sys.argv:  # aceita "03,07", "03 07" ou "3 7"
        resto = ",".join(sys.argv[sys.argv.index("--so") + 1:]).replace(" ", ",")
        so = {x.strip().zfill(2) for x in resto.split(",") if x.strip()}
    lote = json.loads(arq.read_text(encoding="utf-8"))
    cfg = {
        "fontes": (AQUI / "modelo" / "fontes.css").read_text(encoding="utf-8"),
        "logo": (VAULT / "10 - Identidade Visual" / "logo_horizontal.svg").read_text(encoding="utf-8"),
        "assinatura": lote.get("assinatura", "Milena Batistela · Nutricionista"),
        "selo_topo": lote.get("selo_topo", "Nutrição da mulher"),
    }
    pasta = AQUI / "saida" / lote["lote"]
    pasta.mkdir(parents=True, exist_ok=True)
    nav = navegador()
    tmp = Path(tempfile.mkdtemp(prefix="fabrica_"))
    try:
        for p in lote["posts"]:
            pid = p["id"]
            pp = pasta / f"post-{pid}"
            slides = p.get("slides", [])
            p["_imgs"] = [f"slide-{i}.png" if p["formato"] == "carrossel" else ("capa.png" if p["formato"] == "reel" else "imagem.png")
                          for i in range(1, len(slides) + 1)]
            if so and pid not in so:
                continue
            pp.mkdir(exist_ok=True)
            for i, s in enumerate(slides, 1):
                h = tmp / f"p{pid}_{i}.html"
                h.write_text(slide_html(s, i, len(slides), p, cfg), encoding="utf-8")
                fotografa(nav, h, str(pp / p["_imgs"][i - 1]), tmp / "perfil")
            (pp / "legenda.txt").write_text(texto_legenda(p, cfg), encoding="utf-8")
            if p.get("roteiro"):
                (pp / "roteiro.txt").write_text(texto_roteiro(p), encoding="utf-8")
            print(f"post {pid}: {len(slides)} imagem(ns)  {p['titulo']}")
        revisao(lote, cfg, pasta)
        print("Revisão:", pasta / "revisao.html")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
