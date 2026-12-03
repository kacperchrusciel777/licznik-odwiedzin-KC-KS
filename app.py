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
    <title>Licznik odwiedzin KC i KS</title>
</head>
<body>
    <h1>Licznik odwiedzin KC i KS</h1>
    <p>Liczba odwiedzin: <strong>{{ visits }}</strong></p>
</body>
</html>""",
        visits=visits,
    )