import os
import sys
import json
import re
import random
from flask import Flask, request, Response

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot import AccountGenerator, REGION_LIST, SUPER_DIGITS

app = Flask(__name__)

DEFAULT_NAME_BASE = "Sᴀʙʙɪʀ"


def generate_default_name() -> str:
    num_digits = random.randint(3, 6)
    sup = "".join(random.choices(SUPER_DIGITS, k=num_digits))
    return DEFAULT_NAME_BASE + sup


def parse_query(qs: dict):
    """
    qs: {key: [values...]}
    Supports:
      ?BD=count5
      ?region=BD&count=10
      ?prefix=ANAMUL&count=50&region=BD
      ?profix[Name]=ANAMUL&count=50&BD
      ?profix[Name]=ANAMUL&BD=count50
      ?IND=count3
    """
    count = 1
    region = "BD"
    prefix = None

    for key, values in qs.items():
        value = values[0] if values else ""
        key_up = key.upper()
        val_low = str(value).lower()

        if key_up in REGION_LIST:
            region = key_up
            m = re.search(r"count[=\s]*(\d+)", val_low)
            if m:
                count = int(m.group(1))
            continue

        if key.lower() in ("count", "num", "n", "total"):
            try:
                count = int(value)
                continue
            except Exception:
                pass

        if key.lower() in ("region", "reg", "country"):
            if value.upper() in REGION_LIST:
                region = value.upper()
            continue

        if key.lower() in ("prefix", "name", "nickname", "prefixname"):
            prefix = value
            continue
        if "[name]" in key.lower() or "[prefix]" in key.lower():
            prefix = value
            continue

        m = re.match(r"^(?:count|num|c)[=\s]*(\d+)$", val_low)
        if m:
            count = int(m.group(1))
            continue

    count = max(1, min(int(count), 100))
    return count, region, prefix


def _do_gen():
    try:
        qs = {k: request.args.getlist(k) for k in request.args.keys()}
        count, region, prefix = parse_query(qs)

        if not prefix:
            prefix = generate_default_name()

        results = AccountGenerator.generate_batch(
            count=count,
            region=region,
            prefix=prefix,
            active_mode=True,
            max_workers=min(count, 50),
        )

        output = []
        for acc in results:
            output.append({
                "uid":          acc.get("uid", ""),
                "password":     acc.get("password", ""),
                "account_id":   acc.get("account_id", ""),
                "Account_name": acc.get("Account_name", ""),
                "created":      acc.get("created", ""),
                "region":       acc.get("region", ""),
                "access_token": acc.get("access_token", ""),
                "status":       acc.get("status", ""),
                "jwt_token":    acc.get("jwt_token", ""),
            })

        resp = Response(
            json.dumps(output, indent=2, ensure_ascii=False),
            mimetype="application/json; charset=utf-8",
            status=200,
        )
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp

    except Exception as e:
        resp = Response(
            json.dumps([], indent=2),
            mimetype="application/json; charset=utf-8",
            status=200,
        )
        resp.headers["Access-Control-Allow-Origin"] = "*"
        resp.headers["X-Error"] = str(e)[:200]
        return resp


@app.route("/gen", methods=["GET", "POST", "OPTIONS"])
@app.route("/api/gen", methods=["GET", "POST", "OPTIONS"])
@app.route("/", defaults={"path": ""}, methods=["GET", "POST", "OPTIONS"])
@app.route("/<path:path>", methods=["GET", "POST", "OPTIONS"])
def gen_entry(path=""):
    if request.method == "OPTIONS":
        r = Response("", status=204)
        r.headers["Access-Control-Allow-Origin"] = "*"
        r.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        r.headers["Access-Control-Allow-Headers"] = "Content-Type"
        return r
    return _do_gen()


@app.after_request
def _cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp
