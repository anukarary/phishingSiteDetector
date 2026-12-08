"""Small demo API that serves Linka and runs the trained XGBoost model."""

from __future__ import annotations

import ipaddress
import socket
import sys
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit

import joblib
import pandas as pd
import requests
from bs4 import BeautifulSoup
from flask import Flask, jsonify, request, send_from_directory
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent.parent
ML_DIR = ROOT / "ml"
MODEL_PATH = ML_DIR / "models" / "xgboost.pkl"
FEATURES_PATH = ML_DIR / "models" / "feature_names.pkl"
MAX_BYTES = 1_500_000
MAX_REDIRECTS = 3

sys.path.insert(0, str(ML_DIR))
from html_features import extract_html_features  # noqa: E402
from url_features import extract_url_features  # noqa: E402

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 8_000

try:
    model = joblib.load(MODEL_PATH)
    feature_names = joblib.load(FEATURES_PATH)
    if len(feature_names) != 26:
        raise ValueError("Expected 26 trained feature names")
    model_error = None
except Exception as exc:  # Surface setup problems as a useful API response.
    model = None
    feature_names = []
    model_error = str(exc)


class ScanError(Exception):
    """A safe, user-readable scan failure."""


def normalize_url(value: str) -> str:
    value = value.strip()
    if not value:
        raise ScanError("Вэб хаягаа оруулна уу.")
    if not urlsplit(value).scheme:
        value = "https://" + value
    try:
        parts = urlsplit(value)
        hostname = parts.hostname
        port = parts.port
    except ValueError as exc:
        raise ScanError("Хаягийн хэлбэр буруу байна. URL-ээ шалгаад дахин оруулна уу.") from exc
    if parts.scheme not in ("http", "https") or not hostname or " " in value:
        raise ScanError("http:// эсвэл https://-ээр эхэлсэн вэб хаяг оруулна уу.")
    if parts.username or parts.password:
        raise ScanError("Нэвтрэх мэдээлэл агуулсан URL-ийг шалгах боломжгүй.")
    if port is not None and not 1 <= port <= 65535:
        raise ScanError("Портын дугаар буруу байна.")
    netloc = parts.netloc.lower()
    normalized = urlunsplit((parts.scheme.lower(), netloc, parts.path or "/", parts.query, ""))
    return normalized


def ensure_public_host(url: str) -> None:
    host = urlsplit(url).hostname
    if not host:
        raise ScanError("Энэ вэб хаягийн серверийг таньж чадсангүй.")
    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)}
    except socket.gaierror as exc:
        raise ScanError("Энэ домэйн рүү холбогдож чадсангүй. Хаягаа шалгаад дахин оролдоно уу.") from exc
    if not addresses or any(not ipaddress.ip_address(addr).is_global for addr in addresses):
        raise ScanError("Нийтийн вэб хаяг оруулна уу.")


def fetch_page(start_url: str) -> tuple[str, str]:
    """Fetch a small HTML response; validate each redirect and block private IPs."""
    session = requests.Session()
    session.trust_env = False
    session.mount("http://", HTTPAdapter(max_retries=Retry(total=0)))
    session.mount("https://", HTTPAdapter(max_retries=Retry(total=0)))
    current = start_url
    headers = {"User-Agent": "LinkaSafetyDemo/1.0 (URL feature scan)", "Accept": "text/html,application/xhtml+xml"}
    try:
        for _ in range(MAX_REDIRECTS + 1):
            ensure_public_host(current)
            with session.get(current, headers=headers, timeout=(4, 7), allow_redirects=False, stream=True) as response:
                if response.is_redirect:
                    location = response.headers.get("Location")
                    if not location:
                        raise ScanError("Вэбсайтын шилжүүлэлт буруу хариу өглөө.")
                    current = normalize_url(urljoin(current, location))
                    continue
                response.raise_for_status()
                content_type = response.headers.get("Content-Type", "").lower()
                if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                    raise ScanError("Энэ хаяг HTML вэб хуудас буцаасангүй.")
                chunks = []
                received = 0
                for chunk in response.iter_content(16_384):
                    received += len(chunk)
                    if received > MAX_BYTES:
                        raise ScanError("Хуудас хэт том байна. Одоогоор жижиг веб хуудсыг л шалгана.")
                    chunks.append(chunk)
                encoding = response.encoding or "utf-8"
                return b"".join(chunks).decode(encoding, errors="replace"), current
    except ScanError:
        raise
    except requests.Timeout as exc:
        raise ScanError("Хуудас удаан хариуллаа. Дахин оролдоно уу.") from exc
    except requests.RequestException as exc:
        raise ScanError("Хуудаст холбогдож чадсангүй. Энэ нь аюултай гэсэн үг биш; дараа дахин оролдоно уу.") from exc
    raise ScanError("Хэт олон удаа өөр хаяг руу шилжлээ.")


@app.get("/")
def home():
    return send_from_directory(app.static_folder or str(Path(__file__).parent), "index.html")


@app.get("/<path:filename>")
def static_files(filename: str):
    return send_from_directory(Path(__file__).parent, filename)


@app.get("/api/health")
def health():
    return jsonify({"ready": model is not None, "model": "xgboost", "features": len(feature_names)})


@app.post("/api/scan")
def scan():
    if model is None:
        return jsonify({"error": "Model ачаалж чадсангүй. Backend-ийн dependencies болон model файлыг шалгана уу.", "detail": model_error}), 503
    body = request.get_json(silent=True) or {}
    try:
        url = normalize_url(str(body.get("url", "")))
        html, final_url = fetch_page(url)
        features = {**extract_url_features(final_url), **extract_html_features(html, final_url)}
        missing = [name for name in feature_names if name not in features]
        if missing:
            raise ScanError("Model-ийн шаардлагатай feature дутуу байна.")
        ordered = pd.DataFrame([[features[name] for name in feature_names]], columns=feature_names)
        probability = float(model.predict_proba(ordered)[0][1])
        is_phishing = probability >= 0.5
        soup = BeautifulSoup(html, "html.parser")
        return jsonify({
            "url": url,
            "domain": urlsplit(final_url).hostname,
            "verdict": "phishing" if is_phishing else "legitimate",
            "probability": round(probability, 4),
            "phishing_probability": round(probability, 4),
            "features_count": len(features),
            "page_title": soup.title.get_text(" ", strip=True) if soup.title else None,
            "notice": "Энэ бол сургалтын өгөгдөл дээр сурсан загварын таамаглал. Аюулгүй байдлын баталгаа биш."
        })
    except ScanError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Unexpected scan failure")
        return jsonify({"error": "Шалгалт дууссангүй. Түр хүлээгээд дахин оролдоно уу."}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
