import os, sys, json, threading, time, random
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify, render_template_string
from core.engine import FraudDetectionEngine
from core.models import Transaction
from core.simulator import generate_batch, generate_normal_transaction, generate_fraudulent_transaction

app = Flask(__name__)
engine = FraudDetectionEngine()

# Auto-simulate background transactions
def background_simulator():
    time.sleep(2)
    batch = generate_batch(30)
    for txn in batch:
        engine.analyze(txn)
        time.sleep(0.1)

threading.Thread(target=background_simulator, daemon=True).start()


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Fraud Detection System</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Outfit:wght@400;600;700;800&display=swap" rel="stylesheet"/>
<style>
*{margin:0;padding:0;box-sizing:border-box}
:root{
  --bg:#05070f;--s1:#0a0d1a;--s2:#0f1629;--border:#1a2040;
  --text:#e8eaf6;--muted:#4a5280;--accent:#4fc3f7;
  --green:#00e676;--yellow:#ffd740;--orange:#ff9100;--red:#ff1744;
  --font:'IBM Plex Mono',monospace;--sans:'Outfit',sans-serif;
}
body{background:var(--bg);color:var(--text);font-family:var(--sans);min-height:100vh;}
body::before{content:'';position:fixed;inset:0;
  background:radial-gradient(ellipse at 20% 50%,rgba(79,195,247,.04) 0%,transparent 60%),
    radial-gradient(ellipse at 80% 20%,rgba(0,230,118,.03) 0%,transparent 50%);
  pointer-events:none;z-index:0;}
.wrap{max-width:1200px;margin:0 auto;padding:1.5rem;position:relative;z-index:1;}

/* header */
header{display:flex;align-items:center;justify-content:space-between;margin-bottom:2rem;
  padding-bottom:1rem;border-bottom:1px solid var(--border);}
.logo{font-family:var(--sans);font-size:1.4rem;font-weight:800;letter-spacing:-.5px;}
.logo span{color:var(--red);}
.live-badge{display:flex;align-items:center;gap:.4rem;font-size:.7rem;color:var(--green);
  font-family:var(--font);padding:.3rem .7rem;border:1px solid rgba(0,230,118,.3);border-radius:20px;}
.live-dot{width:6px;height:6px;border-radius:50%;background:var(--green);animation:pulse 1.5s ease-in-out infinite;}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.5;transform:scale(1.3)}}

/* stats grid */
.stats{display:grid;grid-template-columns:repeat(5,1fr);gap:1rem;margin-bottom:1.5rem;}
.stat{background:var(--s1);border:1px solid var(--border);border-radius:12px;padding:1.1rem;text-align:center;position:relative;overflow:hidden;}
.stat::after{content:'';position:absolute;top:0;left:0;right:0;height:2px;}
.stat.s-total::after{background:var(--accent);}
.stat.s-flag::after{background:var(--orange);}
.stat.s-block::after{background:var(--red);}
.stat.s-rate::after{background:var(--yellow);}
.stat.s-vol::after{background:var(--green);}
.stat-val{font-family:var(--sans);font-size:1.8rem;font-weight:800;line-height:1;margin-bottom:.3rem;}
.stat-label{font-size:.65rem;color:var(--muted);text-transform:uppercase;letter-spacing:.1em;}
.c-accent{color:var(--accent)}.c-orange{color:var(--orange)}.c-red{color:var(--red)}.c-yellow{color:var(--yellow)}.c-green{color:var(--green)}

/* main grid */
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin-bottom:1.5rem;}

/* panel */
.panel{background:var(--s1);border:1px solid var(--border);border-radius:14px;overflow:hidden;}
.panel-header{padding:.9rem 1.2rem;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;}
.panel-title{font-size:.8rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);}
.panel-body{padding:1.2rem;}

/* simulate buttons */
.sim-btns{display:flex;flex-wrap:wrap;gap:.5rem;}
.sim-btn{padding:.45rem .9rem;border:1px solid;border-radius:8px;font-family:var(--font);
  font-size:.68rem;cursor:pointer;font-weight:500;transition:all .15s;background:transparent;}
.btn-normal{border-color:rgba(0,230,118,.4);color:var(--green);}
.btn-normal:hover{background:rgba(0,230,118,.1);}
.btn-fraud{border-color:rgba(255,23,68,.4);color:var(--red);}
.btn-fraud:hover{background:rgba(255,23,68,.1);}
.btn-batch{border-color:rgba(79,195,247,.4);color:var(--accent);}
.btn-batch:hover{background:rgba(79,195,247,.1);}

/* transaction feed */
.feed{max-height:380px;overflow-y:auto;}
.feed::-webkit-scrollbar{width:3px;}
.feed::-webkit-scrollbar-track{background:transparent;}
.feed::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px;}

.txn-row{display:grid;grid-template-columns:60px 1fr 80px 90px 70px;gap:.5rem;
  padding:.65rem .9rem;border-bottom:1px solid var(--border);font-size:.72rem;align-items:center;
  transition:background .1s;}
.txn-row:hover{background:var(--s2);}
.txn-row.new-row{animation:slideIn .3s ease-out;}
@keyframes slideIn{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:none}}

.txn-id{font-family:var(--font);color:var(--accent);font-size:.65rem;}
.txn-info{min-width:0;}
.txn-merchant{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.txn-user{color:var(--muted);font-size:.65rem;}
.txn-amount{text-align:right;font-family:var(--font);font-weight:500;}
.risk-pill{padding:.15rem .5rem;border-radius:4px;font-size:.6rem;font-weight:700;
  text-align:center;letter-spacing:.06em;text-transform:uppercase;}
.risk-LOW{background:rgba(0,230,118,.15);color:var(--green);}
.risk-MEDIUM{background:rgba(255,215,64,.15);color:var(--yellow);}
.risk-HIGH{background:rgba(255,145,0,.15);color:var(--orange);}
.risk-CRITICAL{background:rgba(255,23,68,.2);color:var(--red);}
.action-pill{font-size:.6rem;font-weight:700;text-align:center;}
.action-ALLOW{color:var(--green);}
.action-MONITOR{color:var(--yellow);}
.action-REVIEW{color:var(--orange);}
.action-BLOCK{color:var(--red);}

/* score bar */
.score-bar-wrap{display:flex;align-items:center;gap:.5rem;}
.score-bar{flex:1;height:4px;background:var(--border);border-radius:2px;overflow:hidden;}
.score-fill{height:100%;border-radius:2px;transition:width .3s;}

/* alerts */
.alert-row{padding:.85rem 1.1rem;border-bottom:1px solid var(--border);font-size:.75rem;}
.alert-row:last-child{border-bottom:none;}
.alert-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:.4rem;}
.alert-merchant{font-weight:700;}
.alert-meta{color:var(--muted);font-size:.67rem;margin-top:.2rem;}
.alert-breakdown{display:flex;flex-wrap:wrap;gap:.3rem;margin-top:.5rem;}
.factor-tag{padding:.1rem .4rem;background:var(--s2);border-radius:4px;font-size:.62rem;
  font-family:var(--font);color:var(--muted);}
.factor-tag.hot{color:var(--orange);}

.empty{padding:2rem;text-align:center;color:var(--muted);font-size:.75rem;}

/* custom txn form */
.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;}
.f-input{width:100%;background:var(--s2);border:1px solid var(--border);border-radius:8px;
  padding:.5rem .75rem;color:var(--text);font-family:var(--font);font-size:.72rem;outline:none;}
.f-label{font-size:.62rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin-bottom:.25rem;display:block;}
.submit-btn{width:100%;margin-top:.75rem;padding:.6rem;background:var(--accent);border:none;
  border-radius:8px;color:#000;font-family:var(--sans);font-weight:700;font-size:.8rem;cursor:pointer;}
#result-box{margin-top:.75rem;padding:.75rem;border-radius:8px;font-size:.72rem;font-family:var(--font);display:none;}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="logo">Fraud<span>Shield</span> · Detection Engine</div>
      <div style="font-size:.7rem;color:var(--muted);margin-top:.2rem;">Inspired by Azure Stream Analytics · Azure ML · Real-time scoring</div>
    </div>
    <div class="live-badge"><div class="live-dot"></div>LIVE</div>
  </header>

  <!-- Stats -->
  <div class="stats" id="stats-bar">
    <div class="stat s-total"><div class="stat-val c-accent" id="s-total">0</div><div class="stat-label">Transactions</div></div>
    <div class="stat s-flag"><div class="stat-val c-orange" id="s-flagged">0</div><div class="stat-label">Flagged</div></div>
    <div class="stat s-block"><div class="stat-val c-red" id="s-blocked">0</div><div class="stat-label">Blocked</div></div>
    <div class="stat s-rate"><div class="stat-val c-yellow" id="s-rate">0%</div><div class="stat-label">Flag Rate</div></div>
    <div class="stat s-vol"><div class="stat-val c-green" id="s-vol">$0</div><div class="stat-label">Volume</div></div>
  </div>

  <div class="grid2">
    <!-- Transaction Feed -->
    <div class="panel">
      <div class="panel-header">
        <span class="panel-title">Live Transaction Feed</span>
        <span style="font-size:.65rem;color:var(--muted);font-family:var(--font);" id="feed-count">0 txns</span>
      </div>
      <div class="txn-row" style="background:var(--s2);font-size:.62rem;color:var(--muted);font-weight:700;text-transform:uppercase;letter-spacing:.08em;">
        <span>ID</span><span>Merchant / User</span><span style="text-align:right">Amount</span><span>Risk</span><span>Action</span>
      </div>
      <div class="feed" id="txn-feed">
        <div class="empty">Simulating transactions...</div>
      </div>
    </div>

    <!-- Fraud Alerts -->
    <div class="panel">
      <div class="panel-header">
        <span class="panel-title">Fraud Alerts</span>
        <span style="font-size:.65rem;color:var(--red);font-family:var(--font);" id="alert-count">0 alerts</span>
      </div>
      <div style="max-height:420px;overflow-y:auto;" id="alerts-feed">
        <div class="empty">No alerts yet</div>
      </div>
    </div>
  </div>

  <!-- Simulate + Custom -->
  <div class="grid2">
    <div class="panel">
      <div class="panel-header"><span class="panel-title">Simulate Transactions</span></div>
      <div class="panel-body">
        <div class="sim-btns">
          <button class="sim-btn btn-normal" onclick="simulate('normal')">Normal Transaction</button>
          <button class="sim-btn btn-fraud" onclick="simulate('high_amount')">High Amount</button>
          <button class="sim-btn btn-fraud" onclick="simulate('high_risk_merchant')">Risky Merchant</button>
          <button class="sim-btn btn-fraud" onclick="simulate('foreign_location')">Foreign Location</button>
          <button class="sim-btn btn-fraud" onclick="simulate('unusual_device')">Unknown Device</button>
          <button class="sim-btn btn-batch" onclick="simulate('batch')">Run Batch (20)</button>
        </div>
        <div id="result-box"></div>
      </div>
    </div>

    <div class="panel">
      <div class="panel-header"><span class="panel-title">Custom Transaction</span></div>
      <div class="panel-body">
        <div class="form-grid">
          <div><label class="f-label">User ID</label><input class="f-input" id="f-user" value="U001" placeholder="U001"/></div>
          <div><label class="f-label">Amount ($)</label><input class="f-input" id="f-amount" type="number" value="250" placeholder="250"/></div>
          <div><label class="f-label">Merchant</label><input class="f-input" id="f-merchant" value="Amazon" placeholder="Amazon"/></div>
          <div><label class="f-label">Category</label>
            <select class="f-input" id="f-category">
              <option>retail</option><option>electronics</option><option>gambling</option>
              <option>crypto</option><option>grocery</option><option>travel</option>
              <option>wire_transfer</option><option>entertainment</option><option>healthcare</option>
            </select>
          </div>
          <div><label class="f-label">Country</label>
            <select class="f-input" id="f-country">
              <option>US</option><option>UK</option><option>IN</option><option>NG</option>
              <option>RU</option><option>SG</option><option>CA</option><option>KP</option>
            </select>
          </div>
          <div><label class="f-label">Device</label>
            <select class="f-input" id="f-device">
              <option>Chrome/Windows</option><option>Safari/iPhone</option>
              <option>Chrome/Android</option><option>Unknown/Unknown</option>
            </select>
          </div>
        </div>
        <button class="submit-btn" onclick="submitCustom()">Analyze Transaction</button>
        <div id="custom-result" style="margin-top:.75rem;font-size:.72rem;font-family:var(--font);display:none;padding:.75rem;border-radius:8px;"></div>
      </div>
    </div>
  </div>
</div>

<script>
function scoreColor(s) {
  if (s >= 0.75) return 'var(--red)';
  if (s >= 0.55) return 'var(--orange)';
  if (s >= 0.35) return 'var(--yellow)';
  return 'var(--green)';
}

async function loadStats() {
  const r = await fetch('/api/stats');
  const d = await r.json();
  document.getElementById('s-total').textContent = d.total;
  document.getElementById('s-flagged').textContent = d.flagged;
  document.getElementById('s-blocked').textContent = d.blocked;
  document.getElementById('s-rate').textContent = d.flag_rate + '%';
  document.getElementById('s-vol').textContent = '$' + d.total_volume.toLocaleString();
}

async function loadFeed() {
  const r = await fetch('/api/transactions?limit=30');
  const txns = await r.json();
  const el = document.getElementById('txn-feed');
  document.getElementById('feed-count').textContent = txns.length + ' txns';
  if (!txns.length) return;
  el.innerHTML = txns.slice(0,30).map(t => `
    <div class="txn-row">
      <span class="txn-id">${t.transaction_id}</span>
      <div class="txn-info">
        <div class="txn-merchant">${t.merchant}</div>
        <div class="txn-user">${t.user_id} · ${t.country}</div>
      </div>
      <span class="txn-amount" style="color:${scoreColor(t.fraud_score)}">$${t.amount.toLocaleString()}</span>
      <span class="risk-pill risk-${t.risk_level}">${t.risk_level}</span>
      <span class="action-pill action-${t.action}">${t.action}</span>
    </div>`).join('');
}

async function loadAlerts() {
  const r = await fetch('/api/alerts');
  const alerts = await r.json();
  const el = document.getElementById('alerts-feed');
  document.getElementById('alert-count').textContent = alerts.length + ' alerts';
  if (!alerts.length) { el.innerHTML = '<div class="empty">No alerts yet</div>'; return; }
  el.innerHTML = alerts.slice(0,20).reverse().map(a => {
    const hot = Object.entries(a.breakdown).filter(([k,v]) => v > 0.5).map(([k]) => k);
    return `<div class="alert-row">
      <div class="alert-header">
        <span class="alert-merchant">${a.merchant}</span>
        <span class="risk-pill risk-${a.risk_level}">${a.risk_level} · ${(a.fraud_score*100).toFixed(0)}%</span>
      </div>
      <div class="alert-meta">${a.user_id} · $${a.amount} · ${a.country} · ${a.action}</div>
      <div class="alert-breakdown">
        ${Object.entries(a.breakdown).map(([k,v]) => `<span class="factor-tag ${v>0.5?'hot':''}">${k}: ${(v*100).toFixed(0)}%</span>`).join('')}
      </div>
    </div>`;
  }).join('');
}

async function simulate(type) {
  const r = await fetch('/api/simulate', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({type})});
  const d = await r.json();
  if (type !== 'batch') {
    const box = document.getElementById('result-box');
    box.style.display = 'block';
    const color = scoreColor(d.fraud_score);
    box.style.background = 'rgba(0,0,0,0.3)';
    box.style.border = '1px solid ' + color;
    box.style.color = color;
    box.innerHTML = `${d.merchant} · $${d.amount} · Score: ${(d.fraud_score*100).toFixed(1)}% · ${d.action}`;
    setTimeout(() => box.style.display = 'none', 4000);
  }
  loadFeed(); loadAlerts(); loadStats();
}

async function submitCustom() {
  const payload = {
    user_id: document.getElementById('f-user').value,
    amount: parseFloat(document.getElementById('f-amount').value),
    merchant: document.getElementById('f-merchant').value,
    merchant_category: document.getElementById('f-category').value,
    country: document.getElementById('f-country').value,
    device: document.getElementById('f-device').value,
  };
  const r = await fetch('/api/analyze', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const d = await r.json();
  const box = document.getElementById('custom-result');
  box.style.display = 'block';
  const color = scoreColor(d.fraud_score);
  box.style.background = 'rgba(0,0,0,0.3)';
  box.style.border = '1px solid ' + color;
  box.style.color = color;
  box.innerHTML = `Score: ${(d.fraud_score*100).toFixed(1)}% · Risk: ${d.risk_level} · Action: ${d.action}<br/>
    ${Object.entries(d.breakdown).map(([k,v]) => `${k}:${(v*100).toFixed(0)}%`).join(' · ')}`;
  loadFeed(); loadAlerts(); loadStats();
}

// Auto-refresh
loadFeed(); loadAlerts(); loadStats();
setInterval(() => { loadFeed(); loadAlerts(); loadStats(); }, 3000);
</script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/stats")
def stats():
    return jsonify(engine.get_stats())

@app.route("/api/transactions")
def get_transactions():
    limit = int(request.args.get("limit", 50))
    txns = engine.transactions[-limit:][::-1]
    return jsonify([t.to_dict() for t in txns])

@app.route("/api/alerts")
def get_alerts():
    return jsonify([a.to_dict() for a in engine.alerts])

@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.json
    txn = Transaction(
        user_id=data.get("user_id", "U001"),
        amount=float(data.get("amount", 100)),
        merchant=data.get("merchant", "Unknown"),
        merchant_category=data.get("merchant_category", "retail"),
        country=data.get("country", "US"),
        device=data.get("device", "Chrome/Windows"),
        ip_address=data.get("ip_address", "0.0.0.0"),
    )
    alert = engine.analyze(txn)
    return jsonify(alert.to_dict())

@app.route("/api/simulate", methods=["POST"])
def simulate():
    from core.simulator import generate_normal_transaction, generate_fraudulent_transaction, generate_batch
    type_ = request.json.get("type", "normal")
    if type_ == "normal":
        txn = generate_normal_transaction()
        alert = engine.analyze(txn)
        return jsonify(alert.to_dict())
    elif type_ == "batch":
        batch = generate_batch(20)
        results = []
        for txn in batch:
            alert = engine.analyze(txn)
            results.append(alert.to_dict())
        return jsonify({"count": len(results), "flagged": sum(1 for r in results if r["fraud_score"] >= 0.55)})
    else:
        txn = generate_fraudulent_transaction(type_)
        alert = engine.analyze(txn)
        return jsonify(alert.to_dict())


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5004))
    print(f"\n🛡️  FraudShield running at http://localhost:{port}\n")
    app.run(host="0.0.0.0", port=port, debug=False)
