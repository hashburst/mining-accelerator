"""Read-only native miner telemetry, local HTTP only."""
import http.client
import json
import math
import time

def count(v):
    return v if type(v) is int and v >= 0 else None

def rate(v):
    return v if type(v) in (int,float) and 0 <= v < float("inf") else None

def normalize(doc):
    connection = doc.get("connection", {})
    results = doc.get("results", {})
    rates = doc.get("hashrate", {}).get("total", [])
    accepted = count(results.get("shares_good"))
    total = count(results.get("shares_total"))
    rejected = total - accepted if total is not None and accepted is not None and total >= accepted else None
    return {"quality":"native-api", "observed_at":time.time(),
            "hashrate_hs":[rate(x) for x in rates[:3]],
            "accepted":accepted,"rejected":rejected,
            "algorithm":connection.get("algo"),"ping_ms":count(connection.get("ping")),
            "connection_uptime_ms":count(connection.get("uptime_ms")),
            "temperature_c":None,"power_w":None,"stale":None,
            "donate_level":count(doc.get("donate_level")),
            "activation_authorized":False}

def collect(port, token):
    if type(port) is not int or not 1 <= port <= 65535 or not token:
        raise ValueError("local port and token required")
    conn = http.client.HTTPConnection("127.0.0.1",port,timeout=3)
    try:
        conn.request("GET","/2/summary",headers={"Authorization":"Bearer "+token})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError("native API rejected request")
        data = response.read(1048577)
        if len(data)>1048576:
            raise ValueError("native API response too large")
        return normalize(json.loads(data))
    finally:
        conn.close()
