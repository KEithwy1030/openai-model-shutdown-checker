#!/usr/bin/env python3
"""Generate OpenAI model shutdown checker static site. Data verified 2026-12-30
from developers.openai.com/api/docs/deprecations and official pricing/model pages."""
import json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://openai-model-shutdown-checker.pages.dev"
GA = "__GA_ID__"

# model: id, display, shutdown, replacement, in_price, out_price (USD/1M, standard), snapshots, note
MODELS = [
 dict(id="gpt-4o", name="GPT-4o", date="2027-01-14", repl="gpt-6-luna", pin=2.50, pout=10.00,
      snaps="gpt-4o-2024-08-06, gpt-4o-2024-11-20", page="gpt-4o-shutdown.html"),
 dict(id="gpt-4o-mini", name="GPT-4o mini", date="2027-01-14", repl="gpt-6-luna", pin=0.15, pout=0.60,
      snaps="gpt-4o-mini-2024-07-18", page="gpt-4o-mini-shutdown.html"),
 dict(id="gpt-4.1", name="GPT-4.1", date="2027-01-14", repl="gpt-6-luna", pin=2.00, pout=8.00,
      snaps="gpt-4.1-2025-04-14", page="gpt-4-1-shutdown.html"),
 dict(id="gpt-4.1-mini", name="GPT-4.1 mini", date="2027-01-14", repl="gpt-6-luna", pin=0.40, pout=1.60,
      snaps="gpt-4.1-mini-2025-04-14", page="gpt-4-1-mini-shutdown.html"),
 dict(id="tts-1", name="tts-1 / tts-1-hd / gpt-4o-mini-tts", date="2027-01-06", repl="gpt-realtime-2.1-mini",
      pin=None, pout=None, snaps="gpt-4o-mini-tts-2025-03-20, gpt-4o-mini-tts-2025-12-15", page="openai-tts-shutdown.html"),
 dict(id="gpt-4o-realtime", name="Realtime & audio (gpt-4o-realtime, gpt-realtime, gpt-audio…)", date="2027-01-20",
      repl="gpt-realtime-2.1 / gpt-audio-1.5", pin=None, pout=None,
      snaps="gpt-realtime-2025-08-28, gpt-audio-2025-08-28, gpt-realtime-mini, gpt-audio-mini, gpt-4o-audio, gpt-4o-mini-realtime, gpt-4o-mini-audio",
      page="openai-realtime-audio-shutdown.html"),
 dict(id="whisper-1", name="whisper-1 / gpt-4o-transcribe", date="2027-02-26",
      repl="gpt-live-transcribe or gpt-transcribe", pin=None, pout=None,
      snaps="gpt-4o-mini-transcribe, gpt-4o-transcribe-diarize; /v1/audio/translations endpoint also ends",
      page="whisper-shutdown.html"),
]
LUNA = dict(pin=0.10, pout=0.50)

CSS = """
:root{--bg:#10151c;--panel:#171e28;--line:#26303d;--ink:#e8edf2;--mut:#93a1b0;--amber:#ffb224;--red:#ff5a4e;--grn:#3ddc97}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:'Space Grotesk',system-ui,sans-serif;line-height:1.55}
a{color:var(--amber)} .wrap{max-width:960px;margin:0 auto;padding:24px 18px 64px}
header.top{display:flex;flex-wrap:wrap;gap:4px;justify-content:space-between;align-items:center;padding:14px 0;border-bottom:1px solid var(--line);font-family:'IBM Plex Mono',monospace;font-size:13px;color:var(--mut)}
header.top b{color:var(--ink)} .dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--red);margin-right:7px;animation:blink 1.6s infinite}
@keyframes blink{50%{opacity:.25}} @media(prefers-reduced-motion:reduce){.dot{animation:none}}
h1{font-size:clamp(30px,5.4vw,50px);line-height:1.08;margin:34px 0 12px;letter-spacing:-.01em}
h2{font-size:24px;margin:40px 0 12px} h3{font-size:18px;margin:26px 0 8px}
p{color:#c7d0da;max-width:68ch}.lede{font-size:18px;color:var(--mut)}
.board{background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden;margin:22px 0}
.board table{width:100%;border-collapse:collapse;font-family:'IBM Plex Mono',monospace;font-size:14px}
.board th{text-align:left;color:var(--mut);font-weight:500;padding:12px 14px;border-bottom:1px solid var(--line);font-size:12px;letter-spacing:.06em}
.board td{padding:12px 14px;border-bottom:1px solid #1e2733;vertical-align:top}
.board tr:last-child td{border-bottom:0}.days{color:var(--amber);font-weight:600;white-space:nowrap}
.days.soon{color:var(--red)} .mid{color:var(--ink)} .repl{color:var(--grn)}
.checker{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:22px;margin:22px 0}
label{display:block;font-size:13px;color:var(--mut);margin:14px 0 6px;font-family:'IBM Plex Mono',monospace}
select,input[type=text],input[type=number]{width:100%;background:#0c1016;color:var(--ink);border:1px solid var(--line);border-radius:9px;padding:12px;font-size:16px;font-family:'IBM Plex Mono',monospace}
input[type=range]{width:100%;accent-color:var(--amber)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:640px){.grid{grid-template-columns:1fr}.board td,.board th{padding:10px 8px;font-size:12.5px}}
.result{margin-top:20px;border-top:1px dashed var(--line);padding-top:18px}
.big{font-size:clamp(26px,4.6vw,38px);font-weight:700;line-height:1.15}
.save{color:var(--grn)} .warn{color:var(--red)}
.kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:16px 0}
.kv div{background:#0c1016;border:1px solid var(--line);border-radius:10px;padding:12px}
.kv span{display:block;font-size:12px;color:var(--mut);font-family:'IBM Plex Mono',monospace}
.kv b{font-size:19px;font-family:'IBM Plex Mono',monospace}
button{background:var(--amber);color:#141414;border:0;border-radius:9px;padding:12px 18px;font-size:15px;font-weight:600;cursor:pointer;font-family:inherit}
button.ghost{background:transparent;color:var(--amber);border:1px solid var(--amber)}
ol.steps li,ul.tick li{margin:8px 0;color:#c7d0da} code{font-family:'IBM Plex Mono',monospace;background:#0c1016;padding:1px 6px;border-radius:5px;color:var(--amber);font-size:.92em}
footer{border-top:1px solid var(--line);margin-top:48px;padding-top:18px;color:var(--mut);font-size:13.5px}
.nav{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}.nav a{border:1px solid var(--line);border-radius:999px;padding:6px 13px;text-decoration:none;color:#c7d0da;font-size:13.5px;font-family:'IBM Plex Mono',monospace}
.nav a:hover{border-color:var(--amber);color:var(--amber)}
"""

def head(title, desc, path):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}/{path[:-5] if path.endswith('.html') else path}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:type" content="website"><meta property="og:url" content="{SITE}/{path[:-5] if path.endswith('.html') else path}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA}');</script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"OpenAI Model Shutdown Checker","applicationCategory":"DeveloperApplication","operatingSystem":"Web","offers":{{"@type":"Offer","price":"0","priceCurrency":"USD"}}}}</script>
</head><body><div class="wrap">
<header class="top"><span><span class="dot"></span><b>MODEL DEPARTURES</b> · OpenAI API</span><span>checked 2026-12-30</span></header>
"""

FOOT = """<footer>Dates and replacements from OpenAI's official
<a href="https://developers.openai.com/api/docs/deprecations" rel="noopener">deprecations page</a>, checked 2026-12-30.
Prices are OpenAI standard-tier list prices per 1M tokens. Dates can change — re-check before you plan around them.
Independent tool, not affiliated with OpenAI. Fine-tuned models follow their base model's shutdown date.</footer>
</div></body></html>"""

NAV = '<nav class="nav">' + "".join(
    f'<a href="{m["page"][:-5]}">{m["id"]}</a>' for m in MODELS) + '<a href="index.html">checker</a></nav>'

def board_rows():
    rows = ""
    for m in MODELS:
        rows += (f'<tr><td class="days" data-date="{m["date"]}">…</td>'
                 f'<td><a class="mid" href="{m["page"][:-5]}">{m["name"]}</a><br><span style="color:var(--mut);font-size:12px">{m["date"]}</span></td>'
                 f'<td class="repl">{m["repl"]}</td></tr>')
    return rows

INDEX_JS = """
const M=__MODELS__, LUNA=__LUNA__;
const $=id=>document.getElementById(id);
function daysLeft(d){const t=new Date();t.setHours(0,0,0,0);return Math.round((new Date(d+'T00:00:00')-t)/864e5)}
document.querySelectorAll('.days').forEach(el=>{const d=daysLeft(el.dataset.date);
 el.textContent=d>0?d+' days':(d===0?'TODAY':'SHUT DOWN'); if(d<=21)el.classList.add('soon')});
function findModel(q){q=(q||'').trim().toLowerCase();if(!q)return null;
 let m=M.find(x=>x.id===q); if(m)return m;
 m=M.find(x=>x.snaps.toLowerCase().includes(q)); if(m)return m;
 m=M.filter(x=>q.startsWith(x.id)).sort((a,b)=>b.id.length-a.id.length)[0]; if(m)return m;
 return M.find(x=>x.id.includes(q))||null}
function fmt(n){return '$'+n.toLocaleString('en-US',{maximumFractionDigits:n<10?2:0})}
function run(){
 const m=findModel($('model').value); const r=$('result');
 const tin=+$('tin').value, tout=+$('tout').value;
 $('tinV').textContent=tin+'M'; $('toutV').textContent=tout+'M';
 if(!m){r.innerHTML='<p class="warn">No match in the announced shutdown list. Check the exact model ID from your API request — a <code>model_not_found</code> error alone does not confirm retirement.</p>';return}
 const d=daysLeft(m.date);
 let html='<div class="big"><code>'+m.id+'</code> stops accepting requests on '+m.date+
   ' — <span class="'+(d<=21?'warn':'')+'">'+(d>0?d+' days left':'already shut down')+'</span>.</div>';
 html+='<div class="kv"><div><span>SHUTDOWN DATE</span><b>'+m.date+'</b></div>'+
  '<div><span>OPENAI REPLACEMENT</span><b style="color:var(--grn)">'+m.repl+'</b></div>';
 if(m.pin!==null){
  const old=tin*m.pin+tout*m.pout, neu=tin*LUNA.pin+tout*LUNA.pout, pct=old>0?Math.round((1-neu/old)*100):0;
  html+='<div><span>YOUR MONTH NOW</span><b>'+fmt(old)+'</b></div>'+
   '<div><span>SAME TOKENS ON gpt-6-luna</span><b class="save">'+fmt(neu)+'</b></div>'+
   '<div><span>LIST-PRICE CHANGE</span><b class="save">−'+pct+'%</b></div></div>';
  html+='<p>'+m.id+' lists at $'+m.pin.toFixed(2)+' in / $'+m.pout.toFixed(2)+' out per 1M tokens; gpt-6-luna at $0.10 / $0.50 (standard tier, prompts up to 272K input tokens; above that Luna bills $0.20 / $0.75). Cheaper on list price is not the same as cheaper per successful task — compare quality, latency and retries on your real inputs before switching.</p>';
 } else {
  html+='</div><p>Audio models are not priced per text token, so there is no like-for-like token math here. Budget for an endpoint change, not just a model-name swap — see the migration notes below.</p>';
 }
 html+='<h3>Migration checklist</h3><ol class="steps">'+
 '<li>Find every place the model ID lives: code, env vars, Supabase Edge Functions, eval graders, fine-tunes (fine-tunes die with their base model).</li>'+
 '<li>Make the model one setting (e.g. <code>OPENAI_MODEL</code>) so the next retirement is a config change.</li>'+
 '<li>Run representative real requests against <code>'+m.repl.split(' / ')[0]+'</code>; compare quality, latency and cost per successful task, including retries.</li>'+
 '<li>Check parameter and tool support on the replacement — do not assume a name swap is enough.</li>'+
 '<li>Switch before '+m.date+', then watch error rates; after shutdown the old ID returns errors, it is not auto-upgraded.</li></ol>';
 r.innerHTML=html;
 const u=new URL(location);u.searchParams.set('model',m.id);u.searchParams.set('in',tin);u.searchParams.set('out',tout);
 history.replaceState(null,'',u); $('share').dataset.url=u.toString();
 if(window.gtag)gtag('event','check_model',{model:m.id});
}
$('model').addEventListener('input',run);$('tin').addEventListener('input',run);$('tout').addEventListener('input',run);
document.querySelectorAll('[data-pick]').forEach(b=>b.onclick=()=>{$('model').value=b.dataset.pick;run()});
$('share').onclick=async()=>{const u=$('share').dataset.url||location.href;
 try{await navigator.clipboard.writeText(u);$('share').textContent='Link copied'}catch(e){prompt('Copy your result link:',u)}};
const q=new URLSearchParams(location.search);
if(q.get('model'))$('model').value=q.get('model');
if(q.get('in'))$('tin').value=q.get('in'); if(q.get('out'))$('tout').value=q.get('out');
run();
"""

def index_page():
    picks = "".join(f'<button class="ghost" data-pick="{m["id"]}" type="button">{m["id"]}</button> ' for m in MODELS[:4])
    js = INDEX_JS.replace("__MODELS__", json.dumps(MODELS)).replace("__LUNA__", json.dumps(LUNA))
    return head("OpenAI Model Shutdown Checker — GPT-4o & GPT-4.1 end Jan 14, 2027",
        "Check when your OpenAI model shuts down, what replaces it, and what the switch does to your monthly bill. GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini end January 14, 2027.",
        "") + f"""
<h1>Your model has a departure date.</h1>
<p class="lede">OpenAI shuts down <b>gpt-4o, gpt-4o-mini, gpt-4.1 and gpt-4.1-mini on January 14, 2027</b> — plain names and dated snapshots alike, fine-tunes included. Speech models go January 6, realtime and audio January 20, Whisper February 26. Type the model ID from your API request and see your deadline, the official replacement, and the cost change.</p>
{NAV}
<div class="checker">
<label for="model">MODEL ID FROM YOUR REQUEST</label>
<input type="text" id="model" value="gpt-4o" autocomplete="off" spellcheck="false" placeholder="e.g. gpt-4o-mini-2024-07-18">
<div style="margin-top:10px">{picks}</div>
<div class="grid">
<div><label>INPUT TOKENS / MONTH — <span id="tinV">10M</span></label><input type="range" id="tin" min="0" max="500" value="10"></div>
<div><label>OUTPUT TOKENS / MONTH — <span id="toutV">2M</span></label><input type="range" id="tout" min="0" max="200" value="2"></div>
</div>
<div class="result" id="result"></div>
<p><button id="share" type="button">Copy shareable result link</button></p>
</div>
<h2>Departure board</h2>
<div class="board"><table><tr><th>COUNTDOWN</th><th>MODEL</th><th>OPENAI REPLACEMENT</th></tr>{board_rows()}</table></div>
<h2>What actually breaks</h2>
<p>After the shutdown date the model no longer accepts requests through the standard API. Nothing on OpenAI's deprecations page says traffic is moved to a newer model for you — if your app still asks for <code>gpt-4o</code> on January 15, it gets errors, not an upgrade. The notice for the GPT-4 family is dated October 14, 2026: about three months, shorter than OpenAI's usual six-month minimum for generally available models.</p>
<p>The replacement OpenAI names for all four text models is <code>gpt-6-luna</code>, its cheapest current tier at $0.10 input / $0.50 output per 1M tokens. Against gpt-4o's $2.50 / $10.00 that is a 95%+ list-price cut; against gpt-4o-mini's $0.15 / $0.60 it is roughly a third cheaper. The catch is behavioral, not financial: run your real prompts against Luna and compare quality and retries before you flip production.</p>
<h2>Where the model name hides</h2>
<ul class="tick">
<li>Environment variables and config files nobody has opened since launch.</li>
<li>Supabase Edge Functions and serverless functions in apps built with Lovable, Bolt or Replit — the model was picked by the builder, not by you.</li>
<li>Eval graders and test assertions that name the old model.</li>
<li>Fine-tuned models: they follow the base model's shutdown schedule.</li>
<li>CI: OpenAI exposes <code>shutdown_date</code> when you retrieve a model — wire it into a build check so the next retirement warns you itself.</li>
</ul>
<script>{js}</script>
""" + FOOT

EXTRA = {
 "gpt-4o": "<p>GPT-4o was the default workhorse of 2024–2025 apps. Its dated snapshots <code>gpt-4o-2024-08-06</code> and <code>gpt-4o-2024-11-20</code> shut down the same day as the plain name — pinning a snapshot does not buy time. At $2.50 / $10.00 per 1M tokens it is also the most expensive model on this board; the same traffic on gpt-6-luna lists at $0.10 / $0.50.</p>",
 "gpt-4o-mini": "<p>The mini is the one most likely to be buried in production code, because it was the cheap default. Luna undercuts it on every line — $0.10 vs $0.15 input, $0.50 vs $0.60 output, cached input $0.01 vs $0.075 — so the migration question is purely whether Luna's answers hold up on your tasks.</p>",
 "gpt-4.1": "<p>GPT-4.1's draw was its 1M-token context window and instruction following. Note Luna's long-context pricing: prompts over 272K input tokens bill at $0.20 input / $0.75 output for the whole request. If your workload is long-document analysis, price that tier, not the headline rate.</p>",
 "gpt-4.1-mini": "<p>At $0.40 / $1.60, GPT-4.1 mini costs four times Luna's input rate. Routing and classification workloads — the classic mini use case — are exactly what Luna is positioned for; test your label agreement rate before and after.</p>",
 "tts-1": "<p>This is the earliest deadline and the nastiest migration: OpenAI warns the listed replacement, <code>gpt-realtime-2.1-mini</code>, <b>cannot run on <code>/v1/audio/speech</code></b>. You must move to the Realtime API, with different voice, audio-format and data-retention requirements — and generated speech may not match your text word for word. If you need an exact reading, compare the full recording against the source text.</p>",
 "gpt-4o-realtime": "<p>January 20 retires the whole older realtime and audio generation: <code>gpt-realtime</code>, <code>gpt-realtime-mini</code>, <code>gpt-audio</code>, <code>gpt-audio-mini</code> and the gpt-4o audio/realtime variants. Realtime models move to <code>gpt-realtime-2.1</code> (mini to <code>gpt-realtime-2.1-mini</code>); audio models move to <code>gpt-audio-1.5</code>. Voice agents need session-level retesting, not a string replace.</p>",
 "whisper-1": "<p>February 26 ends <code>whisper-1</code>, <code>gpt-4o-transcribe</code>, <code>gpt-4o-mini-transcribe</code> and the diarization variant — plus the <code>/v1/audio/translations</code> endpoint itself, replaced by <code>/v1/realtime/translations</code>. OpenAI names <code>gpt-live-transcribe</code> or <code>gpt-transcribe</code> as replacements. If you rely on Whisper's timestamp or language-detection behavior, verify equivalents explicitly.</p>",
}

def model_page(m):
    price = ""
    if m["pin"] is not None:
        old = 10*m["pin"] + 2*m["pout"]; new = 10*LUNA["pin"] + 2*LUNA["pout"]
        pct = round((1-new/old)*100)
        price = f"""<h2>The money</h2>
<div class="kv"><div><span>{m['id'].upper()} LIST</span><b>${m['pin']:.2f} / ${m['pout']:.2f}</b></div>
<div><span>GPT-6-LUNA LIST</span><b class="save">$0.10 / $0.50</b></div>
<div><span>10M IN + 2M OUT, NOW</span><b>${old:,.0f}/mo</b></div>
<div><span>SAME ON LUNA</span><b class="save">${new:,.0f}/mo (−{pct}%)</b></div></div>
<p>Per 1M tokens, standard tier. Luna prompts over 272K input tokens bill $0.20 / $0.75. Run your own volumes in the <a href="index.html?model={m['id']}">checker</a>.</p>"""
    return head(f"{m['name']} shutdown: {m['date']} — replacement and cost",
        f"{m['name']} stops accepting API requests on {m['date']}. OpenAI's recommended replacement is {m['repl']}. Deadline, snapshots affected and migration checklist.",
        m["page"]) + f"""
<h1>{m['name']} shuts down {m['date']}.</h1>
<p class="lede">OpenAI's recommended replacement: <code>{m['repl']}</code>. Also affected: {m['snaps']}.</p>
{NAV}
<div class="board"><table><tr><th>COUNTDOWN</th><th>MODEL</th><th>REPLACEMENT</th></tr>
<tr><td class="days" data-date="{m['date']}">…</td><td class="mid">{m['name']}<br><span style="color:var(--mut);font-size:12px">{m['date']}</span></td><td class="repl">{m['repl']}</td></tr></table></div>
{EXTRA.get(m['id'],'')}
{price}
<h2>Migration checklist</h2>
<ol class="steps">
<li>Search code, env vars, Edge Functions and eval configs for <code>{m['id']}</code> and its snapshots.</li>
<li>Put the model behind one setting so this is the last time you hunt for it.</li>
<li>Replay representative production requests against <code>{m['repl'].split(' / ')[0]}</code>; compare quality, latency, cost per successful task.</li>
<li>Verify parameter, tool and endpoint support on the replacement.</li>
<li>Switch well before {m['date']} and monitor error rates — after shutdown there is no auto-upgrade.</li>
</ol>
<p><a href="index.html?model={m['id']}">Check your own deadline and bill →</a></p>
<script>document.querySelectorAll('.days').forEach(el=>{{const t=new Date();t.setHours(0,0,0,0);const d=Math.round((new Date(el.dataset.date+'T00:00:00')-t)/864e5);el.textContent=d>0?d+' days':(d===0?'TODAY':'SHUT DOWN');if(d<=21)el.classList.add('soon')}})</script>
""" + FOOT

def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    open(os.path.join(ROOT, "assets/style.css"), "w").write(CSS)
    open(os.path.join(ROOT, "index.html"), "w").write(index_page())
    for m in MODELS:
        open(os.path.join(ROOT, m["page"]), "w").write(model_page(m))
    urls = [""] + [m["page"] for m in MODELS]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"<url><loc>{SITE}/{u[:-5] if u.endswith('.html') else u}</loc><lastmod>2026-12-30</lastmod></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(ROOT, "llms.txt"), "w").write(
        "# OpenAI Model Shutdown Checker\nCheck OpenAI model shutdown dates, official replacements and migration cost change. "
        "gpt-4o/gpt-4o-mini/gpt-4.1/gpt-4.1-mini shut down 2027-01-14, replacement gpt-6-luna. "
        "tts-1 family 2027-01-06; realtime/audio 2027-01-20; whisper-1 2027-02-26. Source: developers.openai.com/api/docs/deprecations, checked 2026-12-30.\n")
    open(os.path.join(ROOT, "404.html"), "w").write(head("Not found", "Page not found.", "404.html") +
        '<h1>That departure already left.</h1><p><a href="index.html">Back to the checker</a></p>' + FOOT)
    open(os.path.join(ROOT, "DESIGN.md"), "w").write(
        "# Design\nTemperament: airport departure board for model retirements — dark slate #10151c, amber signal #ffb224, "
        "red for <=21 days, green for replacement/savings. Space Grotesk display + IBM Plex Mono for model IDs and figures. "
        "Memorable element: live countdown board. No stock imagery; the board is the asset.\n")
    print("built", len(urls), "pages")

if __name__ == "__main__":
    main()
