"""Servidor Flask del joc El Lladre del Museu."""

import time

from flask import Flask, jsonify, render_template, request
from werkzeug.serving import WSGIRequestHandler

try:
    from joc import Joc
except ModuleNotFoundError:
    from src.joc import Joc

try:
    from nivell import EN_CURS, PASSOS_PER_SEGON
except ModuleNotFoundError:
    from src.nivell import EN_CURS, PASSOS_PER_SEGON

MAX_PASSOS_PER_PETICIO = 10


def crear_app():
    app = Flask(__name__)
    partida = {"joc": Joc(), "ultim_pas": time.monotonic()}

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/reiniciar")
    def reiniciar():
        partida["joc"] = Joc()
        partida["ultim_pas"] = time.monotonic()
        return jsonify(partida["joc"].a_diccionari())

    @app.post("/api/pas")
    def pas():
        dades = request.get_json(silent=True) or {}
        tecles = dades.get("tecles", [])
        if not isinstance(tecles, list):
            tecles = []

        ara = time.monotonic()
        transcorregut = ara - partida["ultim_pas"]
        passos = int(transcorregut * PASSOS_PER_SEGON + 1e-9)
        passos = max(1, min(MAX_PASSOS_PER_PETICIO, passos))
        if passos == MAX_PASSOS_PER_PETICIO:
            partida["ultim_pas"] = ara
        else:
            partida["ultim_pas"] += passos / PASSOS_PER_SEGON

        joc = partida["joc"]
        for _ in range(passos):
            resultat = joc.pas(tecles)
            if resultat["resultat"] != EN_CURS:
                break
        return jsonify(resultat)

    return app


app = crear_app()

if __name__ == "__main__":
    WSGIRequestHandler.protocol_version = "HTTP/1.1"
    app.run(host="0.0.0.0", port=5000)
