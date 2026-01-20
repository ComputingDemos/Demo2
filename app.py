import json
from pathlib import Path
from flask import Flask, jsonify, render_template_string
from diagnostics import DIAGNOSTICS, run_diagnostic

APP_DIR = Path(__file__).resolve().parent
CONFIG_PATH = APP_DIR / "config.json"

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

INDEX_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <title>{{ app_name }}</title>
    <style>
        body { font-family: system-ui, Arial, sans-serif; margin: 24px; }
        .row { display: flex; gap: 16px; flex-wrap: wrap; }
        .card { border: 1px solid #ddd; border-radius: 10px; padding: 12px 14px; min-width: 260px; }
        button { padding: 8px 10px; cursor: pointer; }
        pre { background: #0b1020; color: #e6e6e6; padding: 12px; border-radius: 10px; overflow-x: auto; }
    </style>
</head>
<body>
    <h1>{{ app_name }}</h1>
    <div class="row">
        {% for key, diag in diagnostics.items() %}
        <div class="card">
            <div><strong>{{ diag.label }}</strong></div>
            <button onclick="runDiag('{{ key }}')">Run</button>
        </div>
        {% endfor %}
    </div>
    <h2>Terminal Output</h2>
    <pre id="out">(no output yet)</pre>
    <script>
        async function runDiag(key) {
            const out = document.getElementById('out');
            out.textContent = `Running ${key}...`;
            const resp = await fetch(`/api/run/${key}`);
            const data = await resp.json();
            out.textContent = `[${data.ran_at}] ${data.label}\\n${data.stdout || data.stderr}`;
        }
    </script>
</body>
</html>"""

app = Flask(__name__)

@app.get("/")
def index():
    cfg = load_config()
    return render_template_string(INDEX_TEMPLATE, app_name=cfg.get("app_name"), diagnostics=DIAGNOSTICS)

@app.get("/api/run/<key>")
def api_run(key):
    if key not in DIAGNOSTICS:
        return jsonify({"error": "Diagnostic not approved"}), 403
    return jsonify(run_diagnostic(key))

if __name__ == "__main__":
    cfg = load_config()
    app.run(host=cfg.get("host"), port=int(cfg.get("port")), debug=bool(cfg.get("debug")))
