#!/usr/bin/env python3
"""
Full-Stack Calculator App — by Shakil Khan
-------------------------------------------
Backend : Python + Flask + SQLite (REST API + calculation history)
Frontend: HTML + CSS + JavaScript (served by Flask)

Run:  pip install -r requirements.txt && python app.py
Open: http://127.0.0.1:5000
"""
import ast
import operator
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
DB = "calculator.db"

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_eval(expression):
    """Safely evaluate a math expression without eval()."""
    def evaluate(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](evaluate(node.left), evaluate(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](evaluate(node.operand))
        raise ValueError("Invalid expression")

    return evaluate(ast.parse(expression, mode="eval").body)


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS history (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   expression TEXT NOT NULL,
                   result TEXT NOT NULL,
                   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
               )"""
        )


# ---------------- REST API ----------------

@app.route("/api/calculate", methods=["POST"])
def calculate():
    data = request.get_json(force=True)
    expression = (data.get("expression") or "").strip()
    if not expression:
        return jsonify({"error": "Expression is required"}), 400
    try:
        result = safe_eval(expression)
    except ZeroDivisionError:
        return jsonify({"error": "Cannot divide by zero"}), 400
    except Exception:
        return jsonify({"error": "Invalid expression"}), 400
    if isinstance(result, float) and result.is_integer():
        result = int(result)
    with get_db() as conn:
        conn.execute(
            "INSERT INTO history (expression, result) VALUES (?, ?)",
            (expression, str(result)),
        )
    return jsonify({"expression": expression, "result": result})


@app.route("/api/history", methods=["GET"])
def history():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM history ORDER BY id DESC LIMIT 20"
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.route("/api/history", methods=["DELETE"])
def clear_history():
    with get_db() as conn:
        conn.execute("DELETE FROM history")
    return jsonify({"cleared": True})


# ---------------- Frontend ----------------

@app.route("/")
def index():
    return INDEX_HTML


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Calculator — Shakil Khan</title>
<style>
  * { box-sizing:border-box; font-family:'Segoe UI', Arial, sans-serif; }
  body { margin:0; min-height:100vh; display:flex; justify-content:center; gap:20px;
         flex-wrap:wrap; background:linear-gradient(135deg,#0f172a,#1e3a8a); padding:40px 16px; }
  .calc { width:320px; background:#111827; border-radius:20px; padding:20px;
          box-shadow:0 20px 50px rgba(0,0,0,.4); height:fit-content; }
  #display { width:100%; height:70px; font-size:32px; text-align:right; padding:10px;
             border:none; border-radius:12px; background:#1f2937; color:#fff; margin-bottom:14px; }
  .grid { display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }
  button { height:58px; font-size:20px; border:none; border-radius:12px;
           background:#374151; color:#fff; cursor:pointer; }
  button:hover { background:#4b5563; }
  button.op { background:#2563eb; }
  button.eq { background:#d4a017; color:#111827; font-weight:bold; }
  button.clear { background:#dc2626; }
  .history { width:300px; background:#fff; border-radius:20px; padding:20px; height:fit-content; }
  .history h3 { margin:0 0 12px; color:#0f172a; }
  .history ul { list-style:none; padding:0; margin:0; }
  .history li { padding:8px 0; border-bottom:1px solid #e2e8f0; color:#334155; }
  .history button { height:auto; font-size:14px; padding:8px 14px; background:#fee2e2;
                    color:#dc2626; margin-top:12px; }
  .sub { color:#cbd5e1; text-align:center; width:100%; margin:0; }
</style>
</head>
<body>
<p class="sub">Full-stack Calculator by Shakil Khan — Flask + SQLite + JavaScript</p>
<div class="calc">
  <input id="display" readonly value="0">
  <div class="grid">
    <button class="clear" onclick="clearAll()">C</button>
    <button class="op" onclick="press('%')">%</button>
    <button class="op" onclick="press('**')">^</button>
    <button class="op" onclick="press('/')">÷</button>
    <button onclick="press('7')">7</button><button onclick="press('8')">8</button>
    <button onclick="press('9')">9</button><button class="op" onclick="press('*')">×</button>
    <button onclick="press('4')">4</button><button onclick="press('5')">5</button>
    <button onclick="press('6')">6</button><button class="op" onclick="press('-')">−</button>
    <button onclick="press('1')">1</button><button onclick="press('2')">2</button>
    <button onclick="press('3')">3</button><button class="op" onclick="press('+')">+</button>
    <button onclick="press('0')">0</button><button onclick="press('.')">.</button>
    <button onclick="backspace()">⌫</button><button class="eq" onclick="calculate()">=</button>
  </div>
</div>
<div class="history">
  <h3>🕘 History</h3>
  <ul id="history"></ul>
  <button onclick="clearHistory()">Clear history</button>
</div>
<script>
const display = document.getElementById('display');
function press(v) { display.value = display.value === '0' ? v : display.value + v; }
function clearAll() { display.value = '0'; }
function backspace() { display.value = display.value.slice(0, -1) || '0'; }
async function calculate() {
  const res = await fetch('/api/calculate', { method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ expression: display.value }) });
  const data = await res.json();
  display.value = data.error ? 'Error' : data.result;
  loadHistory();
}
async function loadHistory() {
  const rows = await (await fetch('/api/history')).json();
  document.getElementById('history').innerHTML =
    rows.map(r => `<li>${r.expression} = <b>${r.result}</b></li>`).join('')
    || '<li>No calculations yet</li>';
}
async function clearHistory() {
  await fetch('/api/history', { method:'DELETE' });
  loadHistory();
}
loadHistory();
</script>
</body>
</html>"""


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
