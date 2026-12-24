import os
import sys
from flask import Flask, Response

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>S9X FF GUEST ACCOUNT GENERATOR</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: radial-gradient(ellipse at top, #0f0f1e 0%, #050508 100%);
    color: #e0e0e0;
    font-family: 'Segoe UI', system-ui, sans-serif;
    min-height: 100vh;
    padding: 30px 16px;
    line-height: 1.6;
  }
  .wrap { max-width: 720px; margin: 0 auto; }
  .hero { text-align: center; margin-bottom: 34px; }
  .hero h1 {
    font-size: clamp(1.6em, 5vw, 2.6em);
    font-weight: 900;
    letter-spacing: 1px;
    background: linear-gradient(90deg, #00ff88, #00d4ff, #ff00ea, #00ff88);
    background-size: 300% 100%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: shine 4s linear infinite;
  }
  @keyframes shine { to { background-position: 300% 0; } }
  .hero p { color: #7a7a8c; margin-top: 6px; font-size: .95em; }
  .card {
    background: rgba(20, 20, 32, .72);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(0, 255, 136, .22);
    border-radius: 14px;
    padding: 22px;
    margin-bottom: 18px;
    box-shadow: 0 8px 30px rgba(0, 255, 136, .08);
  }
  .card h2 {
    color: #00ff88;
    font-size: 1.05em;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
    letter-spacing: .5px;
  }
  .live {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 255, 136, .12);
    color: #00ff88;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: .72em;
    font-weight: 700;
    border: 1px solid rgba(0, 255, 136, .35);
    margin-left: auto;
  }
  .live::before {
    content: '';
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #00ff88;
    animation: pulse 1.6s infinite;
  }
  @keyframes pulse {
    0%,100% { opacity: 1; box-shadow: 0 0 0 0 rgba(0,255,136,.7); }
    50% { opacity: .6; box-shadow: 0 0 0 6px rgba(0,255,136,0); }
  }
  .row {
    display: flex; justify-content: space-between;
    padding: 9px 0;
    border-bottom: 1px dashed rgba(255,255,255,.06);
    font-size: .92em;
  }
  .row:last-child { border-bottom: none; }
  .k { color: #7a7a8c; }
  .v { color: #00d4ff; font-weight: 600; font-family: 'Courier New', monospace; }
  .v.green { color: #00ff88; }
  a { color: #00d4ff; text-decoration: none; }
  a:hover { text-decoration: underline; }
  .endpoint {
    background: #06060c;
    border: 1px solid #1e1e30;
    border-left: 3px solid #00ff88;
    border-radius: 8px;
    padding: 11px 14px;
    font-family: 'Courier New', monospace;
    font-size: .82em;
    color: #00ff88;
    margin: 8px 0 14px;
    word-break: break-all;
    overflow-x: auto;
  }
  .label { color: #7a7a8c; font-size: .82em; margin-top: 12px; letter-spacing: .5px; text-transform: uppercase; }
  .regions {
    display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px;
  }
  .regions span {
    background: rgba(0, 212, 255, .1);
    color: #00d4ff;
    border: 1px solid rgba(0, 212, 255, .3);
    padding: 3px 10px;
    border-radius: 6px;
    font-size: .76em;
    font-family: 'Courier New', monospace;
    font-weight: 600;
  }
  .footer {
    text-align: center; color: #55556a; margin-top: 34px; font-size: .82em;
  }
  .footer b { color: #00ff88; }
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <h1>⚡ S9X FF GUEST ACCOUNT GENERATOR ⚡</h1>
    <p>Free Fire Guest Account Generator API</p>
  </div>

  <div class="card">
    <h2>🌐 API STATUS <span class="live">LIVE</span></h2>
    <div class="row"><span class="k">Version</span><span class="v">v1.0.0</span></div>
    <div class="row"><span class="k">Endpoint</span><span class="v">/gen</span></div>
    <div class="row"><span class="k">Status</span><span class="v green">● Online &amp; Running</span></div>
    <div class="row"><span class="k">Method</span><span class="v">GET / POST</span></div>
  </div>

  <div class="card">
    <h2>📡 API USAGE</h2>

    <div class="label">➤ Basic (region + count)</div>
    <div class="endpoint">/gen?region=BD&amp;count=5</div>

    <div class="label">➤ Shorthand (region=count)</div>
    <div class="endpoint">/gen?BD=count5</div>

    <div class="label">➤ Custom prefix + count + region</div>
    <div class="endpoint">/gen?prefix=ANAMUL&amp;count=50&amp;region=BD</div>

    <div class="label">➤ No prefix (default developer name)</div>
    <div class="endpoint">/gen?IND=count3</div>

    <div class="label">➤ Supported Regions</div>
    <div class="regions">
      <span>BD</span><span>IND</span><span>PK</span><span>SG</span><span>ID</span>
      <span>ME</span><span>TH</span><span>EU</span><span>US</span><span>SAC</span>
      <span>LK</span><span>VN</span><span>BR</span><span>NA</span><span>CIS</span>
    </div>
  </div>

  <div class="card">
    <h2>👨‍💻 DEVELOPER</h2>
    <div class="row">
      <span class="k">Telegram</span>
      <span class="v"><a href="https://t.me/SABBIR_XYZ10" target="_blank">@SABBIR_XYZ10</a></span>
    </div>
    <div class="row">
      <span class="k">Channel</span>
      <span class="v"><a href="https://t.me/Sabuu_x10" target="_blank">t.me/Sabuu_x10</a></span>
    </div>
  </div>

  <div class="footer">
    © 2024 <b>S9X FF</b> · Made with ❤️ by <b>SABBIR</b>
  </div>
</div>
</body>
</html>"""


@app.route("/")
@app.route("/api/index")
def index():
    return Response(HTML, mimetype="text/html; charset=utf-8")
