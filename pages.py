"""HTML page templates for the Local SLM API."""


def _shared_head(title: str, extra_css: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — Local SLM</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
:root{{
--bg:#050505;--surface:rgba(255,255,255,0.03);--surface2:rgba(255,255,255,0.06);--surface3:rgba(255,255,255,0.1);
--border:rgba(255,255,255,0.1);--border2:rgba(255,255,255,0.2);
--text:#ffffff;--text2:#a1a1aa;--text3:#71717a;
--accent:#00F0FF;--accent2:#FF003C;--accent-bg:rgba(0,240,255,0.1);
--green:#39FF14;--green-bg:rgba(57,255,20,0.12);
--red:#FF003C;--red-bg:rgba(255,0,60,0.12);
--blue:#00F0FF;--blue-bg:rgba(0,240,255,0.1);
--amber:#FFE600;--amber-bg:rgba(255,230,0,0.1);
--radius:4px;--radius-sm:2px;
}}
body{{font-family:'Inter',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;line-height:1.5;letter-spacing:-0.02em}}

/* ── Shared Nav ── */
.topnav{{background:rgba(5,5,5,0.8);border-bottom:1px solid var(--border);position:sticky;top:0;z-index:100;backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px)}}
.topnav-inner{{max-width:1300px;margin:0 auto;display:flex;align-items:center;padding:0 32px;height:64px;gap:16px}}
.topnav-brand{{font-weight:700;font-size:1.1rem;color:var(--text);text-transform:uppercase;letter-spacing:0.04em;margin-right:32px;text-decoration:none;display:flex;align-items:center;gap:6px;flex-shrink:0;border-right:1px solid var(--border);padding-right:32px;}}
.topnav-links{{display:flex;gap:24px;flex-wrap:wrap}}
.topnav-link{{font-size:.85rem;font-weight:500;color:var(--text2);text-decoration:none;transition:color .2s;white-space:nowrap;text-transform:uppercase;letter-spacing:0.04em}}
.topnav-link:hover{{color:var(--accent)}}
.topnav-link.active{{color:var(--accent);font-weight:700}}
.topnav-pill{{padding:4px 12px;border:1px solid currentColor;border-radius:2px;font-size:.75rem;font-weight:600;margin-left:auto;flex-shrink:0;text-transform:uppercase;letter-spacing:0.04em}}
.topnav-pill.ok{{color:var(--green);box-shadow:0 0 10px var(--green-bg)}}
.topnav-pill.err{{color:var(--red)}}
.dot-live{{width:6px;height:6px;background:var(--green);display:inline-block;animation:pulse 2s infinite;margin-right:6px;box-shadow:0 0 8px var(--green)}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}

.container{{max-width:1260px;margin:0 auto;padding:32px}}
footer{{text-align:center;padding:24px 0 12px;color:var(--text3);font-size:.74rem;letter-spacing:0.04em;text-transform:uppercase}}
{extra_css}
</style>
</head>
<body>"""


def _nav(active: str = "") -> str:
    links = [
        ("/", "🏠 Home", "home"),
        ("/dashboard", "📊 Dashboard", "dashboard"),
        ("/playground", "✨ Playground", "playground"),
        ("/docs", "📖 API Docs", "docs"),
        ("/health", "💚 Health", "health"),
        ("/models", "🤖 Models", "models"),
        ("/case-study", "📚 Case Study", "case-study"),
    ]
    items = "".join(
        f'<a href="{href}" class="topnav-link {"active" if key == active else ""}">{label}</a>'
        for href, label, key in links
    )
    return f"""
<nav class="topnav">
  <div class="topnav-inner">
    <a href="/" class="topnav-brand">⚡ Local SLM</a>
    <div class="topnav-links">{items}</div>
    <span class="topnav-pill" id="navStatus"></span>
  </div>
</nav>
<script>
fetch('/health').then(r=>r.json()).then(h=>{{
  const el=document.getElementById('navStatus');
  el.className='topnav-pill '+(h.ollama_connected?'ok':'err');
  el.innerHTML=h.ollama_connected?'<span class="dot-live"></span>Ollama Online':'Offline';
}}).catch(()=>{{
  const el=document.getElementById('navStatus');
  el.className='topnav-pill err';el.textContent='Offline';
}});
</script>"""


# ── Home Page ────────────────────────────────────────────────

HOME_EXTRA_CSS = """
.hero{padding:80px 0 60px;border-bottom:1px solid var(--border);margin-bottom:40px;}
.hero h1{font-size:4rem;font-weight:700;letter-spacing:-0.04em;line-height:1;margin-bottom:20px;text-transform:uppercase;background:linear-gradient(90deg,#00F0FF,#FF003C);-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.hero p{color:var(--text2);font-size:1.2rem;max-width:600px;margin-bottom:24px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px;margin-top:24px}
.card{background:var(--surface);border:1px solid var(--border);padding:32px;text-decoration:none;color:var(--text);transition:all .2s;position:relative;display:flex;flex-direction:column;justify-content:space-between;min-height:220px;}
.card:hover{border-color:var(--accent);background:var(--surface2);box-shadow:0 0 20px var(--accent-bg)}
.card-icon{font-size:2rem;margin-bottom:24px;display:inline-block;color:var(--accent)}
.card h3{font-size:1.2rem;font-weight:600;margin-bottom:8px;text-transform:uppercase;letter-spacing:0.02em}
.card p{font-size:.9rem;color:var(--text2);line-height:1.6}
.card-tag{position:absolute;top:24px;right:24px;font-size:.7rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;padding:4px 8px;border:1px solid currentColor;}
.tag-get{color:var(--green);}
.tag-post{color:var(--amber);}
.tag-ui{color:var(--accent);}
.section-title{font-size:1.5rem;font-weight:600;margin:64px 0 24px;display:flex;align-items:center;gap:12px;text-transform:uppercase;letter-spacing:0.02em;border-bottom:1px solid var(--border);padding-bottom:12px;}
.api-table{width:100%;background:transparent;border-collapse:collapse;border-top:1px solid var(--border);}
.api-table th{text-align:left;font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--text2);padding:16px 0;border-bottom:1px solid var(--border2)}
.api-table td{padding:16px 0;font-size:.9rem;border-bottom:1px solid var(--border)}
.api-table tr:hover td{background:var(--surface)}
.method{font-family:'JetBrains Mono',monospace;font-size:.75rem;font-weight:600;padding:2px 8px;border:1px solid currentColor;}
.m-get{color:var(--green)}
.m-post{color:var(--amber)}
.mono{font-family:'JetBrains Mono',monospace;font-size:.85rem;color:var(--accent)}
.tech-stack{display:flex;gap:12px;flex-wrap:wrap;margin-top:32px;}
.tech{border:1px solid var(--border);padding:6px 14px;font-size:.8rem;color:var(--text2);text-transform:uppercase;letter-spacing:0.04em}
"""


def home_page() -> str:
    return (
        _shared_head("Home", HOME_EXTRA_CSS)
        + _nav("home")
        + r"""
<div class="container">
  <div class="hero">
    <h1>⚡ Local SLM</h1>
    <p>Your personal AI inference server. Benchmark, compare, and interact with Small Language Models running locally via Ollama.</p>
    <div class="tech-stack">
      <span class="tech">🐍 FastAPI</span>
      <span class="tech">🦙 Ollama</span>
      <span class="tech">📊 Benchmarking</span>
      <span class="tech">🔒 100% Local</span>
    </div>
  </div>
  <div class="cards">
    <a href="/dashboard" class="card"><span class="card-tag tag-ui">Dashboard</span><span class="card-icon">📊</span><h3>Benchmark Dashboard</h3><p>Run benchmarks, compare models side-by-side, view tokens per second, latency, and read each prompt's full response.</p></a>
    <a href="/docs" class="card"><span class="card-tag tag-ui">Interactive</span><span class="card-icon">📖</span><h3>Swagger API Docs</h3><p>Interactive API documentation. Test every endpoint directly from the browser.</p></a>
    <a href="/health" class="card"><span class="card-tag tag-get">GET</span><span class="card-icon">💚</span><h3>Health Check</h3><p>Verify server and Ollama connectivity. See which models are loaded.</p></a>
    <a href="/models" class="card"><span class="card-tag tag-get">GET</span><span class="card-icon">🤖</span><h3>Available Models</h3><p>List all Ollama models installed on your system.</p></a>
    <a href="/playground" class="card"><span class="card-tag tag-ui">Interactive</span><span class="card-icon">✨</span><h3>Playground</h3><p>Send prompts to multiple models and compare responses side-by-side.</p></a>
  </div>
  <h2 class="section-title">🔗 Complete API Reference</h2>
  <table class="api-table">
    <thead><tr><th>Method</th><th>Endpoint</th><th>Description</th></tr></thead>
    <tbody>
      <tr><td><span class="method m-get">GET</span></td><td class="mono">/</td><td>Navigation hub</td></tr>
      <tr><td><span class="method m-get">GET</span></td><td class="mono">/dashboard</td><td>Benchmark dashboard</td></tr>
      <tr><td><span class="method m-get">GET</span></td><td class="mono">/playground</td><td>Interactive playground</td></tr>
      <tr><td><span class="method m-get">GET</span></td><td class="mono">/docs</td><td>Swagger API docs</td></tr>
      <tr><td><span class="method m-get">GET</span></td><td class="mono">/health</td><td>Server health</td></tr>
      <tr><td><span class="method m-get">GET</span></td><td class="mono">/models</td><td>List models</td></tr>
      <tr><td><span class="method m-get">GET</span></td><td class="mono">/api/benchmark</td><td>Benchmark results JSON</td></tr>
      <tr><td><span class="method m-get">GET</span></td><td class="mono">/api/benchmark/history</td><td>Past test runs</td></tr>
      <tr><td><span class="method m-post">POST</span></td><td class="mono">/api/benchmark/run</td><td>Run benchmark</td></tr>
      <tr><td><span class="method m-post">POST</span></td><td class="mono">/api/benchmark/compare</td><td>Compare multiple models</td></tr>
      <tr><td><span class="method m-post">POST</span></td><td class="mono">/generate</td><td>Generate text</td></tr>
      <tr><td><span class="method m-post">POST</span></td><td class="mono">/generate/compare</td><td>Compare models on same prompt</td></tr>
    </tbody>
  </table>
</div>
<footer>Local SLM API v1.0.0 · Powered by Ollama + FastAPI</footer>
</body></html>"""
    )


# ── Playground Page (Multi-Model Compare) ────────────────────

PLAYGROUND_EXTRA_CSS = """
.pg-header{margin-bottom:48px;border-bottom:1px solid var(--border);padding-bottom:24px;}
.pg-header h1{font-size:2.5rem;font-weight:700;text-transform:uppercase;letter-spacing:-0.03em;color:var(--text);margin-bottom:8px}
.pg-header p{color:var(--text2);font-size:1rem}
.pg-section{background:transparent;border:1px solid var(--border);padding:32px;margin-bottom:32px}
.pg-section h2{font-size:1.1rem;font-weight:600;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:24px;display:flex;align-items:center;gap:8px;color:var(--accent)}
.pg-row{display:flex;gap:24px;align-items:flex-end;flex-wrap:wrap;margin-bottom:24px}
.pg-label{font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--text2);margin-bottom:8px;display:block}
.pg-textarea{background:transparent;border:1px solid var(--border);color:var(--text);padding:16px;font-size:.95rem;font-family:'JetBrains Mono',monospace;resize:vertical;min-height:120px;outline:none;line-height:1.6;width:100%;transition:border-color .2s}
.pg-textarea:focus{border-color:var(--accent);box-shadow:inset 4px 0 0 var(--accent)}
.pg-input{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 16px;font-size:.9rem;font-family:'JetBrains Mono',monospace;outline:none;width:100px;transition:border-color .2s}
.pg-input:focus{border-color:var(--accent)}
.pg-btn{padding:12px 32px;font-size:.85rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;font-family:inherit;cursor:pointer;border:1px solid var(--accent);background:var(--accent-bg);color:var(--accent);transition:all .2s;display:inline-flex;align-items:center;gap:8px}
.pg-btn:hover{background:var(--accent);color:#000;box-shadow:0 0 16px var(--accent-bg)}
.pg-btn:disabled{opacity:.5;cursor:not-allowed;background:transparent;border-color:var(--border);color:var(--text2);box-shadow:none}
.mode-toggle{display:flex;border:1px solid var(--border)}
.mode-btn{padding:10px 24px;font-size:.8rem;font-weight:600;text-transform:uppercase;letter-spacing:0.04em;font-family:inherit;cursor:pointer;border:none;background:transparent;color:var(--text2);transition:all .2s;border-right:1px solid var(--border)}
.mode-btn:last-child{border-right:none}
.mode-btn.active{background:var(--text);color:#000}
.mode-btn:hover:not(.active){background:var(--surface)}
.mc{display:flex;gap:12px;flex-wrap:wrap}
.mc label{display:flex;align-items:center;gap:8px;background:transparent;border:1px solid var(--border);padding:8px 16px;cursor:pointer;transition:all .2s;font-size:.85rem;text-transform:uppercase;letter-spacing:0.04em}
.mc label:hover{border-color:var(--text2)}
.mc label.sel{border-color:var(--accent);color:var(--accent);box-shadow:inset 2px 0 0 var(--accent)}
.mc input{accent-color:var(--accent);cursor:pointer}
.hint{color:var(--text3);font-size:.8rem;margin-top:10px;font-family:'JetBrains Mono',monospace}
.rg{display:grid;gap:24px;margin-top:32px}
.rg.c1{grid-template-columns:1fr}.rg.c2{grid-template-columns:1fr 1fr}.rg.c3{grid-template-columns:1fr 1fr 1fr}
@media(max-width:900px){.rg.c2,.rg.c3{grid-template-columns:1fr}}
.rc{background:transparent;border:1px solid var(--border);display:flex;flex-direction:column;transition:border-color .2s}
.rc:hover{border-color:var(--border2)}
.rc-head{padding:16px 24px;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;background:var(--surface)}
.rc-name{font-weight:600;font-size:.9rem;text-transform:uppercase;letter-spacing:0.04em;color:var(--text)}
.rc-badge{font-size:.7rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;padding:2px 8px;border:1px solid currentColor;}
.b-ok{color:var(--green)}
.b-err{color:var(--red)}
.b-wait{color:var(--amber)}
.rc-body{padding:24px;flex:1}
.rc-out{font-family:'JetBrains Mono',monospace;font-size:.85rem;line-height:1.6;white-space:pre-wrap;word-break:break-word;color:var(--text);max-height:500px;overflow-y:auto;padding-left:16px;border-left:2px solid var(--border2)}
.rc-out.empty{color:var(--text3);border-color:transparent;font-family:inherit;}
.rc-stats{display:flex;gap:16px;flex-wrap:wrap;padding:16px 24px;border-top:1px solid var(--border);font-size:.75rem;color:var(--text2);text-transform:uppercase;letter-spacing:0.04em}
.rc-stats .v{color:var(--accent);font-weight:600;font-family:'JetBrains Mono',monospace;font-size:.85rem}
.cs{background:transparent;border:1px solid var(--border);padding:32px;margin-top:40px}
.cs h3{font-size:1.1rem;font-weight:600;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:24px;color:var(--text)}
.ct{width:100%;border-collapse:collapse}
.ct th{text-align:left;font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--text2);padding:12px 16px;border-bottom:1px solid var(--border2)}
.ct td{padding:16px;font-size:.85rem;border-bottom:1px solid var(--border);font-family:'JetBrains Mono',monospace}
.win{color:var(--green);font-weight:700}
.pg-loader{display:none;padding:32px;color:var(--accent);font-family:'JetBrains Mono',monospace;font-size:.9rem;text-transform:uppercase;letter-spacing:0.08em}
.pg-loader.show{display:flex;align-items:center;gap:12px}
.spin-text{animation:pulse 1.5s infinite}
"""


def playground_page() -> str:
    return (
        _shared_head("Playground", PLAYGROUND_EXTRA_CSS)
        + _nav("playground")
        + r"""
<div class="container">
<div class="pg-header">
  <h1>✨ Playground</h1>
  <p>Send prompts to your local models — compare responses side-by-side</p>
</div>
<div class="pg-section">
  <h2>📝 Input</h2>
  <div>
    <div class="pg-label">Select Models (pick one or more to compare)</div>
    <div class="mc" id="mc">Loading models…</div>
    <div class="hint">💡 Select multiple models to compare responses side-by-side</div>
  </div>
  <div style="margin-top:14px">
    <div class="pg-label">Prompt</div>
    <textarea id="pgP" class="pg-textarea" placeholder="Type your prompt here…"></textarea>
  </div>
  <div class="pg-row" style="margin-top:14px;margin-bottom:0">
    <div><div class="pg-label">Mode</div><div class="mode-toggle"><button class="mode-btn active" id="mT" onclick="sM('text')">Text</button><button class="mode-btn" id="mJ" onclick="sM('json')">JSON</button></div></div>
    <div><div class="pg-label">Temperature</div><input type="number" id="pgTe" class="pg-input" value="0.7" min="0" max="2" step="0.1"></div>
    <div><div class="pg-label">Max Tokens</div><input type="number" id="pgMt" class="pg-input" value="512" min="1" max="4096" step="1"></div>
    <div style="margin-left:auto"><div class="pg-label">&nbsp;</div><button id="pgB" class="pg-btn" onclick="go()">🚀 Generate & Compare</button></div>
  </div>
</div>
<div id="ldr" class="pg-loader"><span class="spin-text">⏳ Generating responses…</span></div>
<div id="rg" class="rg c1"></div>
<div id="cs"></div>
</div>
<footer>Local SLM API v1.0.0 · Powered by Ollama + FastAPI</footer>
<script>
let M='text';
async function init(){try{const m=await(await fetch('/models')).json();document.getElementById('mc').innerHTML=m.models.map(x=>'<label><input type="checkbox" value="'+x.name+'" onchange="tg(this)"> '+x.name+'</label>').join('')}catch(e){document.getElementById('mc').textContent='Failed to load models'}}
function tg(c){c.closest('label').classList.toggle('sel',c.checked)}
function gS(){return[...document.querySelectorAll('.mc input:checked')].map(c=>c.value)}
function sM(m){M=m;document.getElementById('mT').className='mode-btn'+(m==='text'?' active':'');document.getElementById('mJ').className='mode-btn'+(m==='json'?' active':'')}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}
async function go(){
  const models=gS();if(!models.length){alert('Select at least one model');return}
  const prompt=document.getElementById('pgP').value.trim();if(!prompt){alert('Enter a prompt');return}
  const temp=parseFloat(document.getElementById('pgTe').value)||0.7;
  const mt=parseInt(document.getElementById('pgMt').value)||512;
  const btn=document.getElementById('pgB'),ldr=document.getElementById('ldr'),rg=document.getElementById('rg'),cs=document.getElementById('cs');
  btn.disabled=true;btn.innerHTML='⏳ Generating…';ldr.className='pg-loader show';cs.innerHTML='';
  const c=Math.min(models.length,3);rg.className='rg c'+c;
  rg.innerHTML=models.map(m=>'<div class="rc" id="r_'+m.replace(/[:.]/g,'_')+'"><div class="rc-head"><span class="rc-name">🤖 '+m+'</span><span class="rc-badge b-wait">⏳</span></div><div class="rc-body"><div class="rc-out empty">Waiting…</div></div></div>').join('');
  const p=new URLSearchParams({prompt,models:models.join(','),temperature:temp,max_tokens:mt,mode:M});
  try{
    const r=await fetch('/generate/compare?'+p.toString(),{method:'POST'});
    if(!r.ok){const e=await r.json();throw new Error(e.detail||'Failed')}
    const d=await r.json();
    d.results.forEach(res=>{
      const card=document.getElementById('r_'+res.model.replace(/[:.]/g,'_'));if(!card)return;
      const ok=res.status==='success',dur=res.total_duration_ms?(res.total_duration_ms/1000).toFixed(2)+'s':'—';
      let t=res.response;if(M==='json'&&typeof t==='object')t=JSON.stringify(t,null,2);
      card.innerHTML='<div class="rc-head"><span class="rc-name">🤖 '+res.model+'</span><span class="rc-badge '+(ok?'b-ok':'b-err')+'">'+(ok?'✓':'✗')+'</span></div><div class="rc-body"><div class="rc-out">'+esc(t)+'</div></div><div class="rc-stats"><span>⏱️ <span class="v">'+dur+'</span></span><span>📊 <span class="v">'+(res.tokens_generated||0)+'</span> tok</span><span>⚡ <span class="v">'+(res.tokens_per_second||0)+'</span> t/s</span></div>';
    });
    if(d.results.length>=2){
      const ok=d.results.filter(r=>r.status==='success');
      const fast=ok.length?ok.reduce((a,b)=>a.tokens_per_second>b.tokens_per_second?a:b):null;
      cs.innerHTML='<div class="cs"><h3>📊 Comparison Summary</h3><table class="ct"><thead><tr><th>Model</th><th>Duration</th><th>Tokens</th><th>Tok/s</th><th>Status</th></tr></thead><tbody>'+d.results.map(r=>'<tr><td style="font-weight:600;font-family:inherit">'+r.model+'</td><td>'+(r.total_duration_ms?(r.total_duration_ms/1000).toFixed(2)+'s':'—')+'</td><td>'+(r.tokens_generated||0)+'</td><td class="'+(fast&&r.model===fast.model?'win':'')+'">'+(r.tokens_per_second||0)+(fast&&r.model===fast.model?' 🏆':'')+'</td><td>'+(r.status==='success'?'<span style="color:var(--green)">✓</span>':'<span style="color:var(--red)">✗</span>')+'</td></tr>').join('')+'</tbody></table></div>';
    }
  }catch(e){rg.innerHTML='<div class="rc"><div class="rc-body"><div class="rc-out" style="color:var(--red)">Error: '+esc(e.message)+'</div></div></div>'}
  ldr.className='pg-loader';btn.disabled=false;btn.innerHTML='🚀 Generate & Compare';
}
init();
</script>
</body></html>"""
    )


# ── Dashboard Page ───────────────────────────────────────────

DASHBOARD_EXTRA_CSS = """
.dash-header{margin-bottom:48px;border-bottom:1px solid var(--border);padding-bottom:24px}
.dash-header h1{font-size:2.5rem;font-weight:700;text-transform:uppercase;letter-spacing:-0.03em;color:var(--text);margin-bottom:8px}
.dash-header p{color:var(--text2);font-size:1rem}
.controls{background:transparent;border:1px solid var(--border);padding:32px;display:flex;gap:24px;align-items:flex-end;flex-wrap:wrap;margin-bottom:32px}
.controls label{font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--text2);margin-bottom:8px;display:block}
.controls select{background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 16px;font-size:.9rem;font-family:'JetBrains Mono',monospace;cursor:pointer;outline:none;min-width:240px;text-transform:uppercase;letter-spacing:0.04em}
.btn{padding:12px 32px;font-size:.85rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;font-family:inherit;cursor:pointer;border:1px solid var(--accent);background:var(--accent-bg);color:var(--accent);transition:all .2s;display:inline-flex;align-items:center;}
.btn:hover{background:var(--accent);color:#000;box-shadow:0 0 16px var(--accent-bg)}
.btn:disabled{opacity:.5;cursor:not-allowed;border-color:var(--border);background:transparent;color:var(--text2);box-shadow:none}
.btn-green{border-color:var(--green);background:var(--green-bg);color:var(--green)}
.btn-green:hover{background:var(--green);color:#000;box-shadow:0 0 16px var(--green-bg)}
.progress-bar{display:none;margin:32px 0;background:transparent;border:1px solid var(--border);padding:24px}
.progress-bar.show{display:block}
.progress-track{height:2px;background:var(--border2);overflow:hidden;margin-bottom:16px}
.progress-fill{height:100%;width:0;background:var(--accent);transition:width .3s;box-shadow:0 0 10px var(--accent)}
.progress-text{font-size:.8rem;color:var(--accent);font-family:'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:0.08em}
.kpi-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:24px;margin-bottom:32px}
.kpi{background:transparent;border:1px solid var(--border);padding:24px;}
.kpi .label{font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--text2);margin-bottom:12px}
.kpi .val{font-size:2.2rem;font-weight:400;font-family:'JetBrains Mono',monospace;color:var(--text);line-height:1}
.kpi .unit{font-size:.8rem;color:var(--accent);margin-top:8px;text-transform:uppercase;letter-spacing:0.08em}
.results-card{background:transparent;border:1px solid var(--border);margin-bottom:40px}
.results-card h3{padding:24px;font-size:1.1rem;font-weight:600;text-transform:uppercase;letter-spacing:0.04em;border-bottom:1px solid var(--border);color:var(--text)}
.prompt-row{display:flex;align-items:center;padding:16px 24px;gap:24px;border-bottom:1px solid var(--border);font-size:.9rem;cursor:pointer;transition:background .2s}
.prompt-row:hover{background:var(--surface)}
.prompt-row:last-child{border-bottom:none}
.prompt-num{font-family:'JetBrains Mono',monospace;color:var(--text3);font-weight:400;min-width:32px}
.prompt-text{flex:1;color:var(--text)}
.prompt-tps{font-family:'JetBrains Mono',monospace;min-width:80px;text-align:right;color:var(--accent)}
.prompt-lat{font-family:'JetBrains Mono',monospace;min-width:60px;text-align:right;color:var(--text3)}
.status-chip{font-size:.7rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;padding:2px 8px;border:1px solid currentColor;}
.chip-ok{color:var(--green)}
.chip-err{color:var(--red)}
.resp-expand{display:none;padding:24px;background:var(--surface);border-bottom:1px solid var(--border2)}
.resp-expand.open{display:block}
.resp-expand-content{font-family:'JetBrains Mono',monospace;font-size:.85rem;line-height:1.6;white-space:pre-wrap;word-break:break-word;color:var(--text);padding-left:16px;border-left:2px solid var(--accent)}
.model-tabs{display:flex;gap:16px;margin-bottom:32px;flex-wrap:wrap;border-bottom:1px solid var(--border);padding-bottom:16px}
.empty{text-align:left;padding:64px 32px;color:var(--text2);border:1px dashed var(--border)}
.empty .icon{font-size:3rem;margin-bottom:24px;color:var(--accent)}
.history-card{background:transparent;border:1px solid var(--border);margin-top:64px}
.history-card h2{font-size:1.2rem;font-weight:600;text-transform:uppercase;letter-spacing:0.04em;padding:32px 24px 24px;border-bottom:1px solid var(--border)}
.ht{width:100%;border-collapse:collapse}
.ht th{text-align:left;font-size:.75rem;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--text2);padding:16px 24px;border-bottom:1px solid var(--border2)}
.ht td{padding:16px 24px;font-size:.9rem;border-bottom:1px solid var(--border);transition:background .2s}
.ht tr.click{cursor:pointer}
.ht tr.click:hover td{background:var(--surface)}
.hts{font-family:'JetBrains Mono',monospace;font-size:.8rem;color:var(--text3);white-space:nowrap}
.hbadge{font-size:.7rem;font-weight:600;padding:2px 8px;border:1px solid currentColor;}
.hb-ok{color:var(--green)}
.hb-warn{color:var(--amber)}
.hdetail{display:none;padding:24px;background:var(--surface);border-bottom:1px solid var(--border2)}
.hdetail.open{display:block}
.hempty{padding:40px 24px;color:var(--text3);font-size:.9rem;font-family:'JetBrains Mono',monospace}
"""


def dashboard_page() -> str:
    return (
        _shared_head("Dashboard", DASHBOARD_EXTRA_CSS)
        + _nav("dashboard")
        + r"""
<div class="container">
<div class="dash-header">
  <h1>📊 Benchmark Dashboard</h1>
  <p>Run benchmarks, compare models, and track performance over time</p>
</div>
<div class="controls">
  <div><label>Model</label><br><select id="modelSelect"><option>Loading…</option></select></div>
  <button class="btn" id="runBtn" onclick="runBench()">🚀 Run Benchmark</button>
  <button class="btn btn-green" id="compareBtn" onclick="runCompare()">⚔️ Compare All Models</button>
</div>

<div class="progress-bar" id="progressBar">
  <div class="progress-track"><div class="progress-fill" id="progressFill"></div></div>
  <div class="progress-text" id="progressText">Starting…</div>
</div>

<div id="modelTabs" class="model-tabs"></div>
<div id="content"><div class="empty"><div class="icon">📊</div><p>Select a model and click <strong>Run Benchmark</strong> to get started.</p></div></div>

<div class="history-card">
  <h2>🕓 Past Test Runs</h2>
  <div id="historyContent"><div class="hempty">Loading history…</div></div>
</div>
</div>
<footer>Local SLM API v1.0.0 · Powered by Ollama + FastAPI</footer>

<script>
let allData={},currentModel=null,pollTimer=null;

function escHtml(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}

async function init(){
  try{
    const m=await(await fetch('/models')).json();
    const sel=document.getElementById('modelSelect');
    sel.innerHTML=m.models.map(x=>'<option value="'+x.name+'">'+x.name+'</option>').join('');
  }catch(e){}
  try{const r=await fetch('/api/benchmark');if(r.ok){allData=await r.json();renderTabs()}}catch(e){}
  try{const hr=await fetch('/api/benchmark/history');if(hr.ok){renderHistory(await hr.json())}}catch(e){}
}

function renderTabs(){
  const tabs=document.getElementById('modelTabs');
  const models=Object.keys(allData);
  if(!models.length)return;
  tabs.innerHTML=models.map(m=>'<button class="btn" style="font-size:.8rem;padding:6px 16px;background:'+(m===currentModel?'var(--accent)':'transparent')+';color:'+(m===currentModel?'#000':'var(--text2)')+';border-color:'+(m===currentModel?'var(--accent)':'var(--border)')+'" onclick="showModel(\''+m+'\')">'+m+'</button>').join('');
  if(!currentModel||!allData[currentModel])showModel(models[0]);
}

function showModel(m){
  currentModel=m;renderTabs();
  const d=allData[m];if(!d)return;
  const s=d.summary,r=d.results||[];
  let html='<div class="kpi-row">';
  html+='<div class="kpi"><div class="label">Success Rate</div><div class="val">'+(s.success_rate||0)+'%</div></div>';
  html+='<div class="kpi"><div class="label">Avg Tok/s</div><div class="val">'+(s.avg_tokens_per_sec||0)+'</div></div>';
  html+='<div class="kpi"><div class="label">Avg Latency</div><div class="val">'+(s.avg_latency_sec||0)+'</div><div class="unit">seconds</div></div>';
  html+='<div class="kpi"><div class="label">Total Tokens</div><div class="val">'+(s.total_tokens_generated||0).toLocaleString()+'</div></div>';
  html+='</div>';
  html+='<div class="results-card"><h3>📋 Prompt Results ('+m+')</h3>';
  r.forEach((p,i)=>{
    html+='<div class="prompt-row" onclick="document.getElementById(\'resp'+i+'\').classList.toggle(\'open\')">';
    html+='<span class="prompt-num">#'+p.prompt_num+'</span>';
    html+='<span class="prompt-text">'+escHtml(p.prompt)+'</span>';
    html+='<span class="prompt-tps">'+p.tokens_per_sec+' t/s</span>';
    html+='<span class="prompt-lat">'+p.latency_sec+'s</span>';
    html+='<span class="status-chip '+(p.status==='success'?'chip-ok':'chip-err')+'">'+(p.status==='success'?'✓':'✗')+'</span>';
    html+='</div><div class="resp-expand" id="resp'+i+'"><div class="resp-expand-content">'+escHtml(p.response||'No response')+'</div></div>';
  });
  html+='</div>';
  document.getElementById('content').innerHTML=html;
}

async function runBench(){
  const model=document.getElementById('modelSelect').value;
  const btn=document.getElementById('runBtn');
  btn.disabled=true;btn.textContent='⏳ Running…';
  document.getElementById('progressBar').classList.add('show');
  try{
    const r=await fetch('/api/benchmark/run?model='+encodeURIComponent(model),{method:'POST'});
    if(!r.ok){const e=await r.json();alert(e.detail);btn.disabled=false;btn.textContent='🚀 Run Benchmark';document.getElementById('progressBar').classList.remove('show');return}
    pollProgress();
  }catch(e){alert('Error: '+e);btn.disabled=false;btn.textContent='🚀 Run Benchmark';document.getElementById('progressBar').classList.remove('show')}
}

async function runCompare(){
  let models;
  try{const m=await(await fetch('/models')).json();models=m.models.map(x=>x.name)}catch(e){alert('Cannot load models');return}
  if(models.length<2){alert('Need at least 2 models to compare. Install more with: ollama pull <model>');return}
  const btn=document.getElementById('compareBtn');
  btn.disabled=true;btn.textContent='⏳ Comparing…';
  document.getElementById('progressBar').classList.add('show');
  try{
    const r=await fetch('/api/benchmark/compare?models='+encodeURIComponent(models.join(',')),{method:'POST'});
    if(!r.ok){const e=await r.json();alert(e.detail);btn.disabled=false;btn.textContent='⚔️ Compare All Models';document.getElementById('progressBar').classList.remove('show');return}
    pollProgress('compare');
  }catch(e){alert('Error: '+e);btn.disabled=false;btn.textContent='⚔️ Compare All Models';document.getElementById('progressBar').classList.remove('show')}
}

function pollProgress(mode){
  if(pollTimer)clearInterval(pollTimer);
  pollTimer=setInterval(async()=>{
    try{
      const s=await(await fetch('/api/benchmark/status')).json();
      const pf=document.getElementById('progressFill'),pt=document.getElementById('progressText');
      if(s.running){
        const pct=s.total?Math.round(s.progress/s.total*100):0;
        pf.style.width=pct+'%';
        const mInfo=s.total_models>1?' (Model '+(s.current_model_index+1)+'/'+s.total_models+': '+s.model+')':' ('+s.model+')';
        pt.textContent='Running'+mInfo+'… '+s.progress+'/'+s.total+' prompts ('+pct+'%)';
      }else{
        clearInterval(pollTimer);pollTimer=null;
        pf.style.width='100%';pt.textContent='✓ Complete!';
        document.getElementById('runBtn').disabled=false;document.getElementById('runBtn').textContent='🚀 Run Benchmark';
        document.getElementById('compareBtn').disabled=false;document.getElementById('compareBtn').textContent='⚔️ Compare All Models';
        setTimeout(()=>document.getElementById('progressBar').classList.remove('show'),2000);
        const r=await fetch('/api/benchmark');if(r.ok){allData=await r.json();renderTabs()}
        const hr=await fetch('/api/benchmark/history');if(hr.ok){renderHistory(await hr.json())}
      }
    }catch(e){}
  },2000);
}

function renderHistory(history){
  const hc=document.getElementById('historyContent');
  if(!history.length){hc.innerHTML='<div class="hempty">No past tests yet. Run a benchmark to see results here.</div>';return}
  const sorted=history.slice().sort((a,b)=>b.timestamp.localeCompare(a.timestamp));
  let html='<table class="ht"><thead><tr><th>ID</th><th>Timestamp</th><th>Model</th><th>Success</th><th>Avg Tok/s</th><th>Latency</th><th>Tokens</th><th></th></tr></thead><tbody>';
  sorted.forEach((h,i)=>{
    const s=h.summary||{},sr=s.success_rate||0;
    html+='<tr class="click" onclick="document.getElementById(\'hi'+i+'\').classList.toggle(\'open\')">';
    html+='<td style="font-family:\'JetBrains Mono\',monospace;font-size:.76rem;color:var(--text3)">'+(h.run_id||'—')+'</td>';
    html+='<td class="hts">'+h.timestamp+'</td>';
    html+='<td style="font-weight:500">'+h.model+'</td>';
    html+='<td><span class="hbadge '+(sr>=90?'hb-ok':'hb-warn')+'">'+sr+'%</span></td>';
    html+='<td style="font-family:\'JetBrains Mono\',monospace">'+(s.avg_tokens_per_sec||0)+'</td>';
    html+='<td style="font-family:\'JetBrains Mono\',monospace">'+(s.avg_latency_sec||0)+'s</td>';
    html+='<td style="font-family:\'JetBrains Mono\',monospace">'+(s.total_tokens_generated||0).toLocaleString()+'</td>';
    html+='<td style="color:var(--text3)">▶</td></tr>';
    html+='<tr><td colspan="8" style="padding:0"><div class="hdetail" id="hi'+i+'">';
    (h.results||[]).forEach(r=>{
      html+='<div style="display:flex;gap:12px;align-items:center;padding:6px 0;border-top:1px solid var(--border);font-size:.8rem">';
      html+='<span style="font-family:\'JetBrains Mono\',monospace;color:var(--accent2);min-width:24px">#'+r.prompt_num+'</span>';
      html+='<span style="flex:1;color:var(--text2)">'+escHtml(r.prompt)+'</span>';
      html+='<span style="font-family:\'JetBrains Mono\',monospace;min-width:60px">'+r.tokens_per_sec+' t/s</span>';
      html+='<span style="font-family:\'JetBrains Mono\',monospace;color:var(--text3);min-width:50px">'+r.latency_sec+'s</span>';
      html+='<span class="status-chip '+(r.status==='success'?'chip-ok':'chip-err')+'" style="font-size:.65rem">'+(r.status==='success'?'✓':'✗')+'</span></div>';
    });
    html+='</div></td></tr>';
  });
  html+='</tbody></table>';
  hc.innerHTML=html;
}

init();
</script>
</body></html>"""
    )


# ── Case Study Page ──────────────────────────────────────────

CASE_STUDY_EXTRA_CSS = """
.cs-header{margin-bottom:48px;padding:64px 0 32px;border-bottom:1px solid var(--border)}
.cs-header h1{font-size:3.5rem;font-weight:700;letter-spacing:-0.04em;text-transform:uppercase;color:var(--text);margin-bottom:16px;line-height:1}
.cs-header p{color:var(--text2);font-size:1.1rem;max-width:700px}
.cs-content{max-width:900px;line-height:1.7}
.cs-section{background:transparent;border:1px solid var(--border);padding:40px;margin-bottom:40px}
.cs-section h2{font-size:1.5rem;font-weight:600;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:24px;color:var(--accent);display:flex;align-items:center;gap:12px}
.cs-section h2::before{content:"";display:block;width:24px;height:2px;background:currentColor}
.cs-section h3{font-size:1.1rem;font-weight:600;text-transform:uppercase;letter-spacing:0.04em;margin:32px 0 16px;color:var(--text)}
.cs-section p{margin-bottom:24px;color:var(--text2);font-size:1rem}
.cs-section ul, .cs-section ol{margin:0 0 24px 32px;color:var(--text2);font-size:1rem}
.cs-section li{margin-bottom:12px;padding-left:8px}
.cs-section li::marker{color:var(--accent)}
.cs-section strong{color:var(--text);font-weight:600}
.code-block{background:var(--surface);border:1px solid var(--border);padding:24px;font-family:'JetBrains Mono',monospace;font-size:.85rem;color:var(--text);overflow-x:auto;margin:24px 0;border-left:2px solid var(--accent)}
"""

def case_study_page() -> str:
    return (
        _shared_head("Case Study", CASE_STUDY_EXTRA_CSS)
        + _nav("case-study")
        + r"""
<div class="container">
  <div class="cs-header">
    <h1>📚 Project Case Study</h1>
    <p>A deep dive into the architecture, tools, and models underlying the Local SLM API.</p>
  </div>
  
  <div class="cs-content">
    <div class="cs-section">
      <h2>🌐 Website Overview</h2>
      <p>This project is designed as a standalone, localized web server and UI dashboard meant to simplify the interaction with Small Language Models (SLMs) running locally. Instead of relying on external cloud APIs, this whole platform wraps the <strong>Ollama</strong> engine, granting developers a GUI to benchmark and converse with multiple models side-by-side.</p>
      <ul>
        <li><strong>Playground:</strong> Provides a rich UI to test prompts against different local models simultaneously, comparing their outputs and inference speeds.</li>
        <li><strong>Dashboard:</strong> Offers an automated testing environment. It evaluates a pre-defined set of prompts and metrics like success rate, tokens generation speed, and latency.</li>
        <li><strong>API Backend:</strong> A fully-fledged robust REST API proxy interface for programmatic access to the underlying models.</li>
      </ul>
    </div>

    <div class="cs-section">
      <h2>🛠️ Tools Used & Tech Stack</h2>
      <p>The application leverages a modern, async-friendly Python stack integrated with simple, fast vanilla web technologies for the frontend.</p>
      <ul>
        <li><strong>Python 3.10+ & FastAPI:</strong> We use FastAPI to create high-performance, asynchronous HTTP endpoints. It's perfectly suited for the concurrency required when handling I/O operations (like waiting for a language model to generate tokens).</li>
        <li><strong>Httpx:</strong> Used internally by FastAPI to send asynchronous non-blocking HTTP requests to the Ollama service on port <code>11434</code>.</li>
        <li><strong>Uvicorn:</strong> The lightning-fast ASGI web server used to serve the FastAPI application.</li>
        <li><strong>HTML/CSS (Vanilla) & JavaScript:</strong> The frontend avoids complex builds or Webpack pipelines. It's written in raw, injected HTML combined with vanilla CSS properties designed with highly modern, minimalist UI standards (using flexbox, css variables, and glassmorphism components).</li>
      </ul>
    </div>

    <div class="cs-section">
      <h2>🤖 Managing Local Models</h2>
      <p>The core computational engine of this application isn't hosted here; it is safely abstracted to <strong>Ollama</strong>. Ollama handles the heavy lifting of loading gigabytes of weights into the CPU/GPU.</p>
      <p>Our <code>Local SLM API</code> works as an intelligent proxy. It asks Ollama "what models do you have?" (like <code>qwen2.5-coder:3b</code> or <code>llama3.2</code>). When a user inputs a prompt into the UI Playground:</p>
      <ul>
        <li>The internal JS pushes a concurrent <code>POST</code> request to our <code>/generate/compare</code> endpoint.</li>
        <li>The backend creates separate AsyncClient requests toward the local <code>http://localhost:11434/api/generate</code>, monitoring performance metrics like <em>Total Duration</em> and <em>Eval Count</em>.</li>
        <li>These metrics are routed back through the backend and rendered beautifully to the UI.</li>
      </ul>
    </div>

    <div class="cs-section">
      <h2>🏗️ Architecture Workflows</h2>
      <p>The entire pipeline flows cleanly from the client's browser, through the FastAPI application layer, into the Ollama process, and back. Furthermore, this architecture allows for easy <strong>Tool Calling</strong> or strictly structured JSON mode data extractions.</p>
      <h3>The Benchmarking Lifecycle</h3>
      <p>To ensure models operate at acceptable quality and speeds, the dashboard implements a rigorous benchmarking capability:</p>
      <ol>
        <li>User selects a model and clicks "Run Benchmark".</li>
        <li>FastAPI drops the execution into the background using Python's <code>asyncio.create_task()</code>.</li>
        <li>The system evaluates 10 different complex algorithmic and logical questions against the model, measuring latency for each.</li>
        <li>The frontend polls the <code>/api/benchmark/status</code> endpoint asynchronously until completion, rendering an interactive progress bar.</li>
        <li>Results are serialized to a local <code>.json</code> history file for persistence and historical comparisons.</li>
      </ol>
      <p>This completely decouples processing from blocking the main event-loop—the true power of modern FastAPI async endpoints.</p>
    </div>
  </div>
</div>
<footer>Local SLM API v1.0.0 · Powered by Ollama + FastAPI</footer>
</body></html>"""
    )
