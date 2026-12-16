# ModernHost Claude Starter — Chat

A tiny, ready-to-run web chat app powered by [Claude](https://www.anthropic.com/claude).
Deploy it on [ModernHost](https://modernhost.co), connect your Anthropic API key,
and you have a live chatbot at your own URL in a couple of minutes.

It's deliberately small — one Flask file, one HTML page — so it's easy to read
and make your own. Replies **stream in live**, you can **switch models** (Opus /
Sonnet / Haiku) from the header, and **New chat** clears the conversation.

## Deploy on ModernHost (the easy way)

1. In your ModernHost dashboard, go to **Account → Connect your Claude API key**
   and paste your Anthropic key (`sk-ant-…`). It's stored encrypted; usage is
   billed to your own Anthropic account.
2. Go to **Deploy**, choose the **Claude chatbot** template (or paste this repo's
   URL), and deploy.
3. ModernHost injects your key as `ANTHROPIC_API_KEY`, builds the app, and puts it
   live at `your-app.in.modernhost.co` over HTTPS.

That's it — no secrets to paste into code, no SMTP, no config files.

## Run it locally

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...     # your own key
python app.py                           # http://localhost:3000
```

## How it works

- `app.py` — a Flask server. `POST /api/chat` takes `{ "messages": [...], "model": "..." }`
  and **streams** Claude's reply back as Server-Sent Events (`delta` / `done` / `error`).
  `GET /healthz` reports whether a key is present and which models are enabled.
- `templates/index.html` — a zero-dependency chat UI (vanilla JS) that reads the
  SSE stream and types the answer out as it arrives.
- The Claude client is built **lazily**, so the app still boots and shows a
  friendly "connect your key" message if it's deployed before a key is connected.
- The Anthropic SDK reads `ANTHROPIC_API_KEY` from the environment on its own —
  nothing in this repo stores or hardcodes a key. The server only ever uses a
  model from its own allowlist, never an arbitrary one from the browser.

## Make it yours

Everything tunable is an environment variable (set them in the ModernHost
dashboard, no redeploy-from-code needed) or a few lines in `app.py`:

- **Models in the picker:** edit the `MODELS` map in `app.py`.
- **Default model:** `CLAUDE_MODEL` env var (defaults to `claude-opus-5-5`).
- **System prompt / personality:** `CLAUDE_SYSTEM` env var, or edit `SYSTEM`.
- **Response length:** `CLAUDE_MAX_TOKENS` env var (default `2048`).
- **Tools / web search / your own data:** add tools to the `messages.stream(...)`
  call, or load context into the system prompt. (See ModernHost's *AI research
  agent* template for a tool-use example using Claude's built-in web search.)

Built for ModernHost. Bring your own key, bring your own ideas.
