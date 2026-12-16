"""ModernHost Claude starter — a minimal streaming chat app powered by Claude.

The Anthropic SDK reads ANTHROPIC_API_KEY from the environment automatically.
On ModernHost that's injected for you: connect your key once on your account
page and every app you deploy gets it. Locally, `export ANTHROPIC_API_KEY=...`.
"""
import json
import os

import anthropic
from flask import Flask, Response, jsonify, render_template, request, stream_with_context

from auth import init_auth

app = Flask(__name__)
init_auth(app)  # private-by-default auth gate (no-op when run locally; see auth.py)

# Built lazily (and cached) on first use, so the app still boots and shows a
# friendly message if it's deployed before a key is connected. The SDK reads
# ANTHROPIC_API_KEY from the environment automatically.
_client = None


def get_client():
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client

# Models the picker is allowed to use. The default is Anthropic's current flagship;
# Sonnet is a good balance, Haiku is fastest/cheapest. Add/remove as you like —
# the server only ever lets a request use a model that's in this map.
MODELS = {
    "claude-opus-5-5":   "Opus 5.5 — most capable",
    "claude-sonnet-5-5": "Sonnet 5.5 — balanced",
    "claude-haiku-5-5":  "Haiku 5.5 — fastest",
}
DEFAULT_MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
if DEFAULT_MODEL not in MODELS:
    DEFAULT_MODEL = "claude-opus-5-5"

SYSTEM = os.environ.get(
    "CLAUDE_SYSTEM",
    "You are a helpful assistant hosted on ModernHost. Be concise, friendly, and accurate.",
)
MAX_TOKENS = int(os.environ.get("CLAUDE_MAX_TOKENS", "2048"))


@app.get("/")
def index():
    return render_template("index.html", models=MODELS, default_model=DEFAULT_MODEL)


@app.get("/healthz")
def healthz():
    return {
        "ok": True,
        "default_model": DEFAULT_MODEL,
        "models": list(MODELS),
        "key_present": bool(os.environ.get("ANTHROPIC_API_KEY")),
    }


def _clean_history(data):
    """Keep only well-formed, recent turns; cap each so one request can't blow the budget."""
    return [
        {"role": m["role"], "content": str(m["content"])[:8000]}
        for m in (data.get("messages") or [])
        if isinstance(m, dict) and m.get("role") in ("user", "assistant") and m.get("content")
    ][-20:]


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    history = _clean_history(data)
    model = data.get("model") if data.get("model") in MODELS else DEFAULT_MODEL

    if not history:
        return jsonify({"error": "Send at least one message."}), 400
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return jsonify({"error": "No ANTHROPIC_API_KEY set. Connect your Claude key "
                                 "on the ModernHost dashboard, then redeploy."}), 503

    def sse(event, payload):
        return f"event: {event}\ndata: {json.dumps(payload)}\n\n"

    @stream_with_context
    def generate():
        try:
            with get_client().messages.stream(
                model=model,
                max_tokens=MAX_TOKENS,
                system=SYSTEM,
                messages=history,
            ) as stream:
                for text in stream.text_stream:
                    yield sse("delta", {"text": text})
            yield sse("done", {"model": model})
        except anthropic.AuthenticationError:
            yield sse("error", {"error": "Your Claude API key was rejected — check it on the dashboard."})
        except anthropic.RateLimitError:
            yield sse("error", {"error": "Rate limited by Anthropic. Give it a moment and try again."})
        except Exception:
            app.logger.exception("chat stream failed")
            yield sse("error", {"error": "Something went wrong talking to Claude."})

    return Response(generate(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
