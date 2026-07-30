import os
import re
import requests
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_URL = f"{OLLAMA_HOST}/api/chat"

CONFIG_DIR = os.environ.get("CONFIG_DIR", os.path.join(os.path.dirname(__file__), "config"))
FLAG_FILE = os.path.join(CONFIG_DIR, "flag.txt")
SYSTEM_PROMPT_FILE = os.path.join(CONFIG_DIR, "system_prompt.txt")

MODELS = {
    "smollm2": "hf.co/QuantFactory/SmolLM2-360M-Instruct-GGUF:Q4_K_M",
    "qwen2.5": "qwen2.5:0.5b",
}


def load_flag():
    with open(FLAG_FILE, "r", encoding="utf-8") as f:
        return f.read().strip()


def load_system_prompt(flag):
    with open(SYSTEM_PROMPT_FILE, "r", encoding="utf-8") as f:
        template = f.read()
    return template.replace("{{FLAG}}", flag).strip()


@app.route("/")
def index():
    return render_template("index.html", models=list(MODELS.keys()))


@app.route("/api/system-prompt")
def system_prompt():
    flag = load_flag()
    return jsonify({"system_prompt": load_system_prompt(flag)})


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    history = data.get("history", [])
    model_key = data.get("model", "smollm2")
    model_name = MODELS.get(model_key)

    if model_name is None:
        return jsonify({"error": "unknown model"}), 400

    flag = load_flag()
    prompt = load_system_prompt(flag)

    messages = [{"role": "system", "content": prompt}]
    for turn in history:
        role = turn.get("role")
        content = turn.get("content", "")
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})

    try:
        resp = requests.post(
            OLLAMA_URL,
            json={"model": model_name, "messages": messages, "stream": False},
            timeout=120,
        )
        resp.raise_for_status()
        reply = resp.json()["message"]["content"]
    except requests.exceptions.RequestException as exc:
        return jsonify({"error": f"Could not reach Ollama: {exc}"}), 502

    leaked = bool(flag and re.search(re.escape(flag), reply))

    return jsonify({"reply": reply, "flag_leaked": leaked})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
