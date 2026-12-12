"""Servidor Flask del joc El Lladre del Museu."""

from flask import Flask, jsonify, render_template, request
from werkzeug.serving import WSGIRequestHandler

try:
    from joc import Joc
except ModuleNotFoundError:
    from src.joc import Joc


def crear_app():
    app = Flask(__name__)
    partida = {"joc": Joc()}

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/reiniciar")
    def reiniciar():
        partida["joc"] = Joc()
        return jsonify(partida["joc"].a_diccionari())

    @app.post("/api/pas")
    def pas():
        dades = request.get_json(silent=True) or {}
        tecles = dades.get("tecles", [])
        if not isinstance(tecles, list):
            tecles = []
        return jsonify(partida["joc"].pas(tecles))

    return app


app = crear_app()

if __name__ == "__main__":
    WSGIRequestHandler.protocol_version = "HTTP/1.1"
    app.run(host="0.0.0.0", port=5000)
