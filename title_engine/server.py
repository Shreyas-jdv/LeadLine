"""Flask server for LeadLine (title generation).

Serves the LeadLine page (web/index.html) and JSON endpoints that
mirror the command line tool:

    GET  /api/health    -> {"status": "ok"}
    GET  /api/examples  -> the sample paragraphs from data/examples.json
    POST /api/generate  -> {"paragraph": "...", "styles": [...optional...]}
                           returns {"titles": [{"style": ..., "title": ...}]}

Run with:  python -m title_engine.server
"""

import json
import os

from flask import Flask, jsonify, request, send_file

from .generator import generate_titles

BASE = os.path.join(os.path.dirname(__file__), "..")
WEB_INDEX = os.path.join(BASE, "web", "index.html")
EXAMPLES = os.path.join(BASE, "data", "examples.json")

app = Flask(__name__)


@app.get("/")
def index():
    return send_file(os.path.abspath(WEB_INDEX))


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/examples")
def examples():
    with open(EXAMPLES, encoding="utf-8") as handle:
        return jsonify(json.load(handle))


@app.post("/api/generate")
def generate():
    payload = request.get_json(silent=True) or {}
    paragraph = (payload.get("paragraph") or "").strip()
    if not paragraph:
        return jsonify({"error": "A paragraph is required."}), 400
    try:
        titles = generate_titles(paragraph, styles=payload.get("styles"))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"titles": titles})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
