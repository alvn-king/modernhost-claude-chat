# ModernHost Claude Starter — Chat

A tiny, ready-to-run web chat app powered by [Claude](https://www.anthropic.com/claude).
Deploy it on [ModernHost](https://modernhost.co), connect your Anthropic API key,
and you have a live chatbot at your own URL in a couple of minutes.

It's deliberately small — one Flask file, one HTML page — so it's easy to read
and make your own.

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

- `app.py` — a Flask server. `POST /api/chat` takes `{ "messages": [...] }` and
  calls the Claude Messages API, returning `{ "reply": "..." }`. `GET /healthz`
  reports whether a key is present.
- `templates/index.html` — a zero-dependency chat UI (vanilla JS `fetch`).
- The Anthropic SDK reads `ANTHROPIC_API_KEY` from the environment on its own —
  nothing in this repo stores or hardcodes a key.

## Make it yours

- **System prompt / personality:** edit `SYSTEM` in `app.py`.
- **Model:** set the `CLAUDE_MODEL` env var (defaults to `claude-opus-5-5`).
- **Streaming replies:** swap `client.messages.create(...)` for
  `client.messages.stream(...)` and stream tokens to the page via SSE.
- **Tools / your own data:** add tool definitions to the `messages.create` call,
  or load context into the system prompt.

Built for ModernHost. Bring your own key, bring your own ideas.
