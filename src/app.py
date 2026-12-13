"""Servidor Flask del joc El Lladre del Museu."""

import time
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.serving import WSGIRequestHandler

try:
    from joc import Joc
except ModuleNotFoundError:
    from src.joc import Joc

try:
    from nivell import EN_CURS, PASSOS_PER_SEGON, VICTORIA
except ModuleNotFoundError:
    from src.nivell import EN_CURS, PASSOS_PER_SEGON, VICTORIA

try:
    from ranquing import (
        MISSATGE_NO_ES_POT_DESAR,
        MISSATGE_NOM_NO_VALID,
        afegir_puntuacio,
        obtenir_ranquing,
    )
except ModuleNotFoundError:
    from src.ranquing import (
        MISSATGE_NO_ES_POT_DESAR,
        MISSATGE_NOM_NO_VALID,
        afegir_puntuacio,
        obtenir_ranquing,
    )

MAX_PASSOS_PER_PETICIO = 10

FITXER_RANQUING_PER_DEFECTE = str(
    Path(__file__).resolve().parent.parent / "data" / "ranquing.json"
)


def crear_app():
    app = Flask(__name__)
    app.config.setdefault("FITXER_RANQUING", FITXER_RANQUING_PER_DEFECTE)
    partida = {
        "joc": Joc(),
        "ultim_pas": time.monotonic(),
        "puntuacio_desada": False,
    }

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/reiniciar")
    def reiniciar():
        partida["joc"] = Joc()
        partida["ultim_pas"] = time.monotonic()
        partida["puntuacio_desada"] = False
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

    @app.get("/api/ranquing")
    def consultar_ranquing():
        return jsonify(obtenir_ranquing(app.config["FITXER_RANQUING"]))

    @app.post("/api/ranquing")
    def desar_puntuacio():
        joc = partida["joc"]
        if joc.resultat != VICTORIA or partida["puntuacio_desada"]:
            return jsonify({"error": MISSATGE_NO_ES_POT_DESAR}), 409

        dades = request.get_json(silent=True) or {}
        if not isinstance(dades, dict):
            dades = {}
        nom = dades.get("nom")
        temps = joc.temps_passos // PASSOS_PER_SEGON
        try:
            top = afegir_puntuacio(
                app.config["FITXER_RANQUING"], nom, temps
            )
        except ValueError:
            return jsonify({"error": MISSATGE_NOM_NO_VALID}), 400
        partida["puntuacio_desada"] = True
        return jsonify(top), 201

    return app


app = crear_app()

if __name__ == "__main__":
    WSGIRequestHandler.protocol_version = "HTTP/1.1"
    app.run(host="0.0.0.0", port=5000)
