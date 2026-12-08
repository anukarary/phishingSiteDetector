# Linka web app

Responsive Mongolian URL scanner UI with a Flask backend connected to the trained XGBoost model in `../ml/models` and the existing 26 URL/HTML feature extractors in `../ml`.

## Run locally

Use Python 3.10 or newer. From this folder, create/activate a virtual environment if desired, then install dependencies and start the server:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python server.py
```

Open <http://127.0.0.1:5000>. Keep the model files under `ml/models` in the repository. The root page and API are served from the same local server; opening `index.html` directly will not call the backend.

## Scan behavior

The API accepts `POST /api/scan` with JSON `{"url":"example.com"}`. It fetches a small HTML response, extracts 13 URL and 13 HTML features, orders them with `feature_names.pkl`, and predicts with `xgboost.pkl` using a 0.5 threshold. Label 1 is treated as phishing, matching the training scripts. The response gives the model probability and a user-facing notice that a model result is not a safety guarantee.

For a classroom prototype, the server limits redirects, response size, timeout, and rejects hosts resolving to non-public IP addresses. It is not a production URL reputation service; deploy behind a properly hardened network service before exposing it to the public internet.
