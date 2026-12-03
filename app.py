import os

from flask import Flask, render_template_string
from redis import Redis

app = Flask(__name__)

redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
redis_client = Redis.from_url(redis_url)


@app.get("/")
def index():
    visits = redis_client.incr("visits")

    return render_template_string(
        """<!doctype html>
<html lang="pl">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Licznik odwiedzin KC i KS</title>
    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            min-height: 100vh;
            display: grid;
            place-items: center;
            padding: 24px;
            font-family: system-ui, sans-serif;
            color: #f1f5f9;
            background: radial-gradient(ellipse at top, #1d3446, #0b1522 70%);
        }

        .card {
            width: min(100%, 440px);
            padding: clamp(24px, 7vw, 48px);
            border: 1px solid #35495b;
            border-radius: 24px;
            background: #142333;
            box-shadow: 0 24px 60px #0005;
            text-align: center;
        }

        h1 {
            margin: 0;
            font-size: clamp(1.35rem, 5vw, 1.8rem);
        }

        .count {
            margin: 24px 0 12px;
            color: #91efcb;
            font-size: clamp(3rem, 16vw, 6rem);
            font-weight: 750;
            font-variant-numeric: tabular-nums;
            line-height: 1;
            overflow-wrap: anywhere;
        }

        .hint {
            margin: 0;
            color: #b7c8d8;
            line-height: 1.5;
        }

        .credits {
            margin-top: 24px;
            padding-top: 16px;
            border-top: 1px solid #35495b;
            color: #b7c8d8;
            font-size: 0.875rem;
        }
    </style>
</head>
<body>
    <main class="card">
        <h1>Licznik odwiedzin</h1>
        <p class="count">{{ visits }}</p>
        <p class="hint">Odśwież stronę, aby dodać kolejną wizytę.</p>
        <footer class="credits">Projekt KC i KS</footer>
    </main>
</body>
</html>""",
        visits=visits,
    )