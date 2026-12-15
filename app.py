"""ModernHost Claude starter — a minimal chat app powered by Claude.

The Anthropic SDK reads ANTHROPIC_API_KEY from the environment automatically.
On ModernHost that's injected for you: connect your key once on your account
page and every app you deploy gets it. Locally, `export ANTHROPIC_API_KEY=...`.
"""
import os

import anthropic
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
client = anthropic.Anthropic()                      # reads ANTHROPIC_API_KEY from env

MODEL  = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
SYSTEM = ("You are a helpful assistant hosted on ModernHost. "
          "Be concise, friendly, and accurate.")


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/healthz")
def healthz():
    return {"ok": True, "model": MODEL, "key_present": bool(os.environ.get("ANTHROPIC_API_KEY"))}


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    # Keep only well-formed, recent turns; cap size so one request can't blow the budget.
    history = [
        {"role": m["role"], "content": str(m["content"])[:8000]}
        for m in (data.get("messages") or [])
        if isinstance(m, dict) and m.get("role") in ("user", "assistant") and m.get("content")
    ][-20:]
    if not history:
        return jsonify({"error": "Send at least one message."}), 400
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return jsonify({"error": "No ANTHROPIC_API_KEY set. Connect your Claude key "
                                 "on the ModernHost dashboard, then redeploy."}), 503
    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM,
            messages=history,
        )
        reply = "".join(b.text for b in resp.content if b.type == "text")
        return jsonify({"reply": reply})
    except anthropic.AuthenticationError:
        return jsonify({"error": "Your Claude API key was rejected — check it on the dashboard."}), 502
    except anthropic.RateLimitError:
        return jsonify({"error": "Rate limited by Anthropic. Give it a moment and try again."}), 429
    except Exception:
        app.logger.exception("chat call failed")
        return jsonify({"error": "Something went wrong talking to Claude."}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
