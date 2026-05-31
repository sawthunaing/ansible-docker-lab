#!/usr/bin/env python3
"""
Ansible Control — web dashboard.

Runs inside the 'control' container. It shells out to the same Ansible
that the CLI uses (same inventory.ini / ansible.cfg), so the dashboard and
the command line stay perfectly in sync.

Endpoints:
  GET  /              -> the dashboard page
  GET  /api/status    -> ping every node, report up/down   (ping module)
  GET  /api/command   -> run `uname -a` on every node       (command module)
  POST /api/playbook  -> run playbook.yml                    (apt + service)
"""
import os
import re
import subprocess
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

PROJECT_DIR = "/ansible"
NODES = ["node1", "node2", "node3"]

# Clean, color-free output we can display verbatim
ENV = {**os.environ, "ANSIBLE_NOCOLOR": "true", "ANSIBLE_CONFIG": "/ansible/ansible.cfg"}


def run(cmd, timeout):
    """Run a command in the project dir and capture combined output."""
    try:
        proc = subprocess.run(
            cmd, cwd=PROJECT_DIR, env=ENV, timeout=timeout,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        return proc.returncode, proc.stdout
    except subprocess.TimeoutExpired:
        return 124, f"Timed out after {timeout}s"


@app.route("/api/status")
def status():
    # `-o` = one line per host, easy to parse for SUCCESS / UNREACHABLE
    _, out = run(["ansible", "ubuntu", "-m", "ping", "-o"], timeout=30)
    result = {n: "down" for n in NODES}
    for line in out.splitlines():
        m = re.match(r"^(\S+)\s+\|\s+(\w+)", line)
        if m and m.group(1) in result:
            result[m.group(1)] = "up" if m.group(2) == "SUCCESS" else "down"
    return jsonify({"nodes": result, "raw": out})


@app.route("/api/command")
def command():
    rc, out = run(["ansible", "ubuntu", "-m", "command", "-a", "uname -a"], timeout=30)
    return jsonify({"rc": rc, "output": out})


@app.route("/api/playbook", methods=["POST"])
def playbook():
    rc, out = run(["ansible-playbook", "playbook.yml"], timeout=180)
    return jsonify({"rc": rc, "output": out})


@app.route("/")
def index():
    return render_template_string(PAGE, nodes=NODES)


PAGE = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ansible Control</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root{
    --bg:#0c0e12; --panel:#13161d; --panel-2:#171b23; --line:#262c38;
    --text:#e6e9ef; --muted:#7d8696; --accent:#ffb000; --up:#3ddc84; --down:#ff5d5d;
    --mono:'IBM Plex Mono',monospace; --sans:'IBM Plex Sans',sans-serif;
  }
  *{box-sizing:border-box}
  body{
    margin:0; background:var(--bg); color:var(--text); font-family:var(--sans);
    background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);
    background-size:44px 44px; background-position:center;
  }
  body::before{content:"";position:fixed;inset:0;background:radial-gradient(circle at 50% 0%,rgba(255,176,0,.06),transparent 60%);pointer-events:none}
  .wrap{max-width:980px;margin:0 auto;padding:40px 24px 80px;position:relative}
  header{display:flex;align-items:baseline;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:30px;flex-wrap:wrap;gap:12px}
  h1{font-family:var(--mono);font-weight:600;font-size:20px;letter-spacing:.18em;margin:0;text-transform:uppercase}
  h1 .dot{color:var(--accent)}
  .summary{font-family:var(--mono);font-size:13px;color:var(--muted)}
  .summary b{color:var(--up)}
  .grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:30px}
  .card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:20px;position:relative;overflow:hidden}
  .card::after{content:"";position:absolute;top:0;left:0;right:0;height:2px;background:var(--line)}
  .card.up::after{background:var(--up)} .card.down::after{background:var(--down)}
  .card .name{font-family:var(--mono);font-weight:600;letter-spacing:.1em;font-size:15px}
  .card .state{display:flex;align-items:center;gap:8px;margin-top:14px;font-family:var(--mono);font-size:12px;text-transform:uppercase;letter-spacing:.1em;color:var(--muted)}
  .led{width:9px;height:9px;border-radius:50%;background:var(--muted)}
  .up .led{background:var(--up);box-shadow:0 0 0 0 rgba(61,220,132,.6);animation:pulse 2s infinite}
  .down .led{background:var(--down)}
  @keyframes pulse{0%{box-shadow:0 0 0 0 rgba(61,220,132,.5)}70%{box-shadow:0 0 0 8px rgba(61,220,132,0)}100%{box-shadow:0 0 0 0 rgba(61,220,132,0)}}
  .controls{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:24px}
  button{font-family:var(--mono);font-size:13px;letter-spacing:.06em;border:1px solid var(--line);background:var(--panel-2);color:var(--text);padding:11px 18px;border-radius:8px;cursor:pointer;transition:.15s}
  button:hover:not(:disabled){border-color:var(--accent);color:var(--accent)}
  button:disabled{opacity:.5;cursor:not-allowed}
  button.primary{background:var(--accent);color:#000;border-color:var(--accent);font-weight:600}
  button.primary:hover:not(:disabled){filter:brightness(1.08);color:#000}
  .console-label{font-family:var(--mono);font-size:11px;letter-spacing:.18em;color:var(--muted);text-transform:uppercase;margin-bottom:8px}
  pre.console{background:#070809;border:1px solid var(--line);border-radius:10px;padding:18px;font-family:var(--mono);font-size:12.5px;line-height:1.6;color:#cfd6e0;min-height:160px;max-height:440px;overflow:auto;white-space:pre-wrap;margin:0}
  .spin{display:inline-block;width:12px;height:12px;border:2px solid var(--line);border-top-color:var(--accent);border-radius:50%;animation:rot .7s linear infinite;vertical-align:-1px;margin-right:6px}
  @keyframes rot{to{transform:rotate(360deg)}}
  @media(max-width:640px){.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Ansible Control <span class="dot">//</span> mission control</h1>
    <div class="summary" id="summary">scanning…</div>
  </header>

  <div class="grid" id="grid">
    {% for n in nodes %}
    <div class="card" id="card-{{n}}">
      <div class="name">{{n}}</div>
      <div class="state"><span class="led"></span><span class="label">unknown</span></div>
    </div>
    {% endfor %}
  </div>

  <div class="controls">
    <button id="btn-refresh" onclick="refresh()">↻ Refresh status</button>
    <button id="btn-info" onclick="sysinfo()">⌗ System info (uname -a)</button>
    <button id="btn-run" class="primary" onclick="runPlaybook()">▶ Run playbook</button>
  </div>

  <div class="console-label">console</div>
  <pre class="console" id="console">Ready. Status auto-refreshes every 15 seconds.</pre>
</div>

<script>
const $ = id => document.getElementById(id);
const log = t => { $('console').textContent = t; };

async function refresh(){
  $('btn-refresh').disabled = true;
  try{
    const r = await fetch('/api/status'); const d = await r.json();
    let up = 0;
    for(const [name,state] of Object.entries(d.nodes)){
      const card = $('card-'+name); if(!card) continue;
      card.className = 'card ' + state;
      card.querySelector('.label').textContent = state === 'up' ? 'reachable' : 'unreachable';
      if(state === 'up') up++;
    }
    const total = Object.keys(d.nodes).length;
    $('summary').innerHTML = `<b>${up}</b> / ${total} nodes online`;
  }catch(e){ log('Error fetching status: ' + e); }
  $('btn-refresh').disabled = false;
}

async function sysinfo(){
  log('Running: ansible ubuntu -m command -a "uname -a"\n');
  const r = await fetch('/api/command'); const d = await r.json();
  log(d.output);
}

async function runPlaybook(){
  const b = $('btn-run'); b.disabled = true;
  $('console').innerHTML = '<span class="spin"></span>Running playbook… (installing nginx can take ~30s)';
  try{
    const r = await fetch('/api/playbook', {method:'POST'}); const d = await r.json();
    log(d.output + '\n\n[exit code ' + d.rc + ']');
    refresh();
  }catch(e){ log('Error: ' + e); }
  b.disabled = false;
}

refresh();
setInterval(refresh, 15000);
</script>
</body>
</html>
"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
