"""
Stand-alone Flask web and API application for Track B (EC2/Ansible/Jenkins deployment).
Runs lightweight service on port 5000 with Nginx proxying port 80 to 5000.
Zero-cost, Free Tier (t2.micro / t3.micro) friendly.
"""
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import math
import sqlite3
import os
import time

app = Flask(__name__)
CORS(app)

DB_PATH = os.environ.get('DB_PATH', '/var/app/data.db')

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            base REAL,
            exponent REAL,
            result TEXT,
            timestamp INTEGER
        )
    ''')
    conn.commit()
    conn.close()

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Math Power App - EC2 & Ansible Edition</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #f8fafc;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .card {
            background: rgba(30, 41, 59, 0.7);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 16px;
            padding: 32px;
            width: 100%;
            max-width: 480px;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5);
        }
        .badge {
            display: inline-block;
            background: rgba(16, 185, 129, 0.15);
            color: #34d399;
            font-size: 12px;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 9999px;
            margin-bottom: 16px;
            border: 1px solid rgba(16, 185, 129, 0.3);
        }
        h1 { font-size: 24px; font-weight: 700; margin-bottom: 8px; color: #fff; }
        p.subtitle { color: #94a3b8; font-size: 14px; margin-bottom: 24px; }
        .form-group { margin-bottom: 16px; }
        label { display: block; font-size: 13px; font-weight: 600; color: #cbd5e1; margin-bottom: 6px; }
        input {
            width: 100%;
            background: #0f172a;
            border: 1px solid #334155;
            color: #fff;
            padding: 10px 14px;
            border-radius: 8px;
            font-size: 15px;
            outline: none;
            transition: border-color 0.2s;
        }
        input:focus { border-color: #38bdf8; }
        button {
            width: 100%;
            background: #2563eb;
            color: #fff;
            border: none;
            padding: 12px;
            border-radius: 8px;
            font-weight: 600;
            cursor: pointer;
            font-size: 15px;
            transition: background 0.2s;
            margin-top: 8px;
        }
        button:hover { background: #1d4ed8; }
        .result-box {
            margin-top: 20px;
            padding: 14px;
            border-radius: 8px;
            background: #0f172a;
            border: 1px solid #334155;
            display: none;
        }
        .result-title { font-size: 12px; color: #94a3b8; text-transform: uppercase; margin-bottom: 4px; }
        .result-value { font-size: 18px; font-weight: 700; color: #38bdf8; word-break: break-all; }
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">Track B: EC2 + Ansible + Jenkins</span>
        <h1>To the Power of Math!</h1>
        <p class="subtitle">Provisioned by Terraform &bull; Configured with Ansible</p>
        
        <div class="form-group">
            <label for="base">Base Number</label>
            <input type="number" id="base" step="any" placeholder="e.g. 2">
        </div>
        <div class="form-group">
            <label for="exponent">Power Of (Exponent)</label>
            <input type="number" id="exponent" step="any" placeholder="e.g. 8">
        </div>
        <button id="calcBtn" onclick="calculate()">Calculate</button>

        <div id="resultBox" class="result-box">
            <div class="result-title">Result</div>
            <div id="resultVal" class="result-value"></div>
        </div>
    </div>

    <script>
        async function calculate() {
            const base = document.getElementById('base').value;
            const exponent = document.getElementById('exponent').value;
            const resBox = document.getElementById('resultBox');
            const resVal = document.getElementById('resultVal');
            const btn = document.getElementById('calcBtn');

            if (base === '' || exponent === '') {
                alert('Please enter both base and exponent.');
                return;
            }

            btn.disabled = true;
            btn.textContent = 'Calculating...';

            try {
                const res = await fetch('/api/calculate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ base: parseFloat(base), exponent: parseFloat(exponent) })
                });
                const data = await res.json();
                resVal.textContent = data.result;
                resBox.style.display = 'block';
            } catch (err) {
                resVal.textContent = 'Error contacting backend';
                resBox.style.display = 'block';
            } finally {
                btn.disabled = false;
                btn.textContent = 'Calculate';
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_PAGE)

@app.route('/health')
def health():
    return jsonify({"status": "healthy", "track": "Track B (EC2/Ansible)", "timestamp": int(time.time())}), 200

@app.route('/api/calculate', methods=['POST'])
def calculate():
    try:
        data = request.get_json(force=True) or {}
        base = float(data.get('base', 0))
        exponent = float(data.get('exponent', 0))

        try:
            val = math.pow(base, exponent)
            res_str = str(val) if not (math.isinf(val) or math.isnan(val)) else "Out of range"
        except OverflowError:
            res_str = "Overflow: Number too large"

        ts = int(time.time())
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('INSERT INTO calculations (base, exponent, result, timestamp) VALUES (?, ?, ?, ?)',
                        (base, exponent, res_str, ts))
            conn.commit()
            conn.close()
        except Exception as db_err:
            print("DB write error:", db_err)

        return jsonify({'result': res_str, 'base': base, 'exponent': exponent}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    try:
        init_db()
    except Exception:
        pass
    app.run(host='0.0.0.0', port=5000)
