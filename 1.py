from __future__ import annotations

import os

import requests
from flask import Flask, render_template_string

app = Flask(__name__)

NTFY_SERVER = os.getenv("NTFY_SERVER", "https://ntfy.sh")
NTFY_TOPIC = os.getenv("NTFY_TOPIC", "pacer_hacer_bans")
NTFY_CLICK_URL = os.getenv("NTFY_CLICK_URL", "https://www.google.com")
NTFY_MESSAGE = os.getenv("NTFY_MESSAGE", NTFY_CLICK_URL)

INDEX_HTML = """\
<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="utf-8" />
    <title>Flask + ntfy POC</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 40px; }
      code { background: #f2f2f2; padding: 2px 6px; border-radius: 4px; }
      button { padding: 10px 16px; font-size: 16px; cursor: pointer; }
      .ok { color: #1b7f2a; }
      .err { color: #b00020; }
    </style>
  </head>
  <body>
    <h1>Flask + ntfy POC</h1>
    <p>Topico: <code>{{ topic }}</code></p>
    <p>Click URL: <code>{{ click_url }}</code></p>
    {% if sent is not none %}
      <p class="{{ 'ok' if sent else 'err' }}">
        {{ 'Enviado com sucesso.' if sent else 'Erro ao enviar.' }} {{ details }}
      </p>
    {% endif %}
    <form method="post" action="/send">
      <button type="submit">Enviar notificacao</button>
    </form>
  </body>
</html>
"""


@app.get("/")
def index() -> str:
    return render_template_string(
        INDEX_HTML,
        topic=NTFY_TOPIC,
        click_url=NTFY_CLICK_URL,
        sent=None,
        details="",
    )


@app.post("/send")
def send() -> str:
    url = f"{NTFY_SERVER.rstrip('/')}/{NTFY_TOPIC}"
    headers = {
        "Title": "Flask POC",
        "Click": NTFY_CLICK_URL,
    }
    try:
        response = requests.post(
            url,
            data=NTFY_MESSAGE.encode("utf-8"),
            headers=headers,
            timeout=10,
        )
        ok = response.status_code < 400
        details = f"(status {response.status_code})"
    except requests.RequestException as exc:
        ok = False
        details = f"({exc})"

    return render_template_string(
        INDEX_HTML,
        topic=NTFY_TOPIC,
        click_url=NTFY_CLICK_URL,
        sent=ok,
        details=details,
    )


if __name__ == "__main__":
    app.run(debug=True)
