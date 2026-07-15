import threading
import time

from flask import Flask, jsonify, render_template

import scanner

app = Flask(__name__)
_lock = threading.Lock()
_last_result = {"devices": [], "scanned_at": None}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/scan")
def api_scan():
    with _lock:
        devices = scanner.scan()
        _last_result["devices"] = devices
        _last_result["scanned_at"] = time.time()
    return jsonify(_last_result)


if __name__ == "__main__":
    local_ip, _ = scanner.get_local_ip_and_prefix()
    print(f"Open this on your phone (same WiFi): http://{local_ip}:5000")
    app.run(host="0.0.0.0", port=5000)
