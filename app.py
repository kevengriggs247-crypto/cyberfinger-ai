#!/usr/bin/env python3
"""
Cyberfinger AI by Keven Griggs — web wrapper.

Dependency-free Python web app around the Cyberfinger loop engine.
Run locally:  python3 app.py
Then open:    http://localhost:8000

For deployment, most Python hosts can run:  python3 app.py
The port is read from the PORT environment variable when present.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from cyberfinger import analyze_claim

MAX_BODY_BYTES = 64 * 1024

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cyberfinger AI by Keven Griggs</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: system-ui, -apple-system, Segoe UI, sans-serif;
    background: radial-gradient(1000px 600px at 50% -10%, #123a5c, #050b14 60%);
    color: #e8f4ff; min-height: 100vh; padding: 32px 16px;
  }
  main { max-width: 760px; margin: 0 auto; }
  h1 { font-size: clamp(2rem, 6vw, 3.4rem); margin: 0 0 4px; letter-spacing: .02em; }
  .byline { color: #8fd0ff; margin: 0 0 6px; font-weight: 600; }
  .tagline { color: #c7e6ff; font-style: italic; margin: 0 0 24px; }
  .card {
    background: rgba(10, 28, 48, .85); border: 1px solid #1f4d73;
    border-radius: 16px; padding: 20px; margin-bottom: 16px;
  }
  label { display: block; font-weight: 650; margin: 14px 0 6px; }
  textarea, input {
    width: 100%; padding: 12px; border-radius: 10px; border: 1px solid #2a628f;
    background: #07182b; color: #e8f4ff; font: inherit;
  }
  button {
    margin-top: 18px; width: 100%; padding: 14px; border: 0; border-radius: 12px;
    background: #1f9dff; color: white; font: inherit; font-weight: 750; cursor: pointer;
  }
  button:hover { background: #4db4ff; }
  .score { font-size: 2.6rem; font-weight: 800; }
  .muted { color: #9fc6e8; }
  .flag {
    display: inline-block; margin: 3px 4px 3px 0; padding: 4px 9px;
    border: 1px solid #7a4b12; background: #2b1d05; color: #ffd28a;
    border-radius: 999px; font-size: .85rem;
  }
  code { word-break: break-all; color: #8fd0ff; }
  h2 { text-transform: capitalize; margin-bottom: 4px; }
</style>
</head>
<body>
<main>
  <h1>Cyberfinger AI</h1>
  <p class="byline">by Keven Griggs</p>
  <p class="tagline">Identity at the quantum edge. Truth you can verify.</p>

  <section class="card">
    <p>Biometric quantum physics · truth-seeking cybersecurity · AI · metaphysics</p>
    <p class="muted">Cyberfinger does not trust the first scan. Paste a claim and run the
    critical thinking loop: surface, pattern, source, root.</p>

    <label for="claim">Claim or signal</label>
    <textarea id="claim" rows="4" placeholder="Paste a claim, post, or signal here..."></textarea>

    <label for="source">Source (who said it?)</label>
    <input id="source" placeholder="Optional, but deep seeking needs a source">

    <label for="evidence">Evidence (one checkable fact per line)</label>
    <textarea id="evidence" rows="3" placeholder="Optional"></textarea>

    <button id="run" type="button">Run the loop</button>
  </section>

  <section class="card" id="result" hidden></section>

  <p class="muted">The score measures how well-supported and checkable a claim is.
  It is not a verdict that a claim is true or false.</p>
</main>
<script>
const result = document.getElementById('result');
document.getElementById('run').addEventListener('click', async () => {
  const claim = document.getElementById('claim').value.trim();
  if (!claim) { alert('Paste a claim first.'); return; }
  const evidence = document.getElementById('evidence').value
    .split('\\n').map(s => s.trim()).filter(Boolean);
  const response = await fetch('/api/analyze', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      claim,
      source: document.getElementById('source').value.trim() || null,
      evidence
    })
  });
  const data = await response.json();
  result.hidden = false;
  result.replaceChildren();

  const score = document.createElement('div');
  score.className = 'score';
  score.textContent = data.support_score + '/100';
  result.append(score);

  const verdict = document.createElement('p');
  verdict.textContent = data.verdict;
  result.append(verdict);

  if (data.flags.length) {
    const flags = document.createElement('p');
    for (const flag of data.flags) {
      const chip = document.createElement('span');
      chip.className = 'flag';
      chip.textContent = flag;
      flags.append(chip);
    }
    result.append(flags);
  }

  for (const loop of data.loops) {
    const h = document.createElement('h2');
    h.textContent = loop.layer;
    result.append(h);
    const q = document.createElement('p');
    q.className = 'muted';
    q.textContent = loop.question;
    result.append(q);
    const ul = document.createElement('ul');
    for (const finding of loop.findings) {
      const li = document.createElement('li');
      li.textContent = finding;
      ul.append(li);
    }
    result.append(ul);
  }

  const fp = document.createElement('p');
  fp.innerHTML = 'Fingerprint: <code></code>';
  fp.querySelector('code').textContent = data.fingerprint;
  result.append(fp);
  result.scrollIntoView({behavior: 'smooth'});
});
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload).encode("utf-8"), "application/json")

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")
        elif self.path == "/health":
            self._send_json(200, {"status": "ok", "service": "cyberfinger-ai"})
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802 - stdlib handler API
        if self.path != "/api/analyze":
            self._send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY_BYTES:
            self._send_json(413, {"error": "request body missing or too large"})
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            claim = str(payload.get("claim", "")).strip()
            source = payload.get("source") or None
            evidence = payload.get("evidence") or []
            if not claim:
                raise ValueError("claim is required")
            if not isinstance(evidence, list):
                raise ValueError("evidence must be a list")
            evidence = [str(item) for item in evidence if str(item).strip()]
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            self._send_json(400, {"error": str(exc)})
            return

        report = analyze_claim(claim, source=str(source) if source else None, evidence=evidence)
        self._send_json(200, asdict(report))

    def log_message(self, format: str, *args: object) -> None:
        # Keep deployment logs readable.
        print("%s - %s" % (self.address_string(), format % args))


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Cyberfinger AI live on http://0.0.0.0:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
