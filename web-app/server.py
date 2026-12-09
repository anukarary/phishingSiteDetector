"""Public Linka web service and private proxy to the ML service."""

from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urljoin

import requests
from flask import Flask, jsonify, request, send_from_directory

PUBLIC_DIR = Path(__file__).resolve().parent / "public"
ML_SERVICE_URL = os.environ.get("ML_SERVICE_URL", "").strip()
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 8_000


def ml_endpoint(path: str) -> str:
    if not ML_SERVICE_URL:
        raise RuntimeError("Vercel service binding ML_SERVICE_URL is not configured")
    return urljoin(ML_SERVICE_URL.rstrip("/") + "/", path.lstrip("/"))


@app.get("/")
def home():
    return send_from_directory(PUBLIC_DIR, "index.html")


@app.get("/api/health")
def health():
    try:
        response = requests.get(ml_endpoint("api/health"), timeout=(2, 5))
        return jsonify(response.json()), response.status_code
    except (RuntimeError, requests.RequestException, ValueError):
        return jsonify({"ready": False, "model": "xgboost", "error": "ML service is unavailable"}), 503


@app.post("/api/scan")
def scan():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("url"), str):
        return jsonify({"error": "URL хаяг JSON body дотор байх ёстой."}), 400
    try:
        response = requests.post(ml_endpoint("api/scan"), json={"url": payload["url"]}, timeout=(5, 55))
        try:
            data = response.json()
        except ValueError:
            return jsonify({"error": "ML service буруу хариу буцаалаа."}), 502
        return jsonify(data), response.status_code
    except RuntimeError:
        return jsonify({"error": "Vercel ML service binding тохируулагдаагүй байна."}), 503
    except requests.Timeout:
        return jsonify({"error": "Шалгалт хугацаандаа дууссангүй. Дахин оролдоно уу."}), 504
    except requests.RequestException:
        return jsonify({"error": "ML service-т холбогдож чадсангүй."}), 502


@app.get("/<path:filename>")
def public_assets(filename: str):
    return send_from_directory(PUBLIC_DIR, filename)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
