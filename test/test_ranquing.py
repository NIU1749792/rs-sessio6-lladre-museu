"""Tests del rànquing (GS-25..GS-29)."""

import json

import src.app as modul_app
from src.joc import Joc
from src.nivell import PASSOS_PER_SEGON, VICTORIA


def preparar_partida_guanyada(monkeypatch, temps_passos):
    """Substitueix el Joc perquè la propera partida comenci guanyada."""

    class JocGuanyat(Joc):
        def __init__(self, *arguments, **claus):
            super().__init__(*arguments, **claus)
            self.resultat = VICTORIA
            self.temps_passos = temps_passos

    monkeypatch.setattr(modul_app, "Joc", JocGuanyat)


def escriure_ranquing(fitxer, puntuacions):
    fitxer.write_text(json.dumps(puntuacions), encoding="utf-8")


def test_gs25_desar_el_nom_despres_de_guanyar(
    app, client, tmp_path, monkeypatch
):
    fitxer = tmp_path / "ranquing.json"
    app.config["FITXER_RANQUING"] = str(fitxer)
    preparar_partida_guanyada(monkeypatch, 42 * PASSOS_PER_SEGON)
    client.post("/api/reiniciar")

    resposta = client.post("/api/ranquing", json={"nom": "Anna"})

    assert resposta.status_code == 201
    assert resposta.get_json() == [{"nom": "Anna", "temps": 42}]
    assert json.loads(fitxer.read_text(encoding="utf-8")) == [
        {"nom": "Anna", "temps": 42}
    ]


def test_gs26_un_nom_buit_es_rebutja(app, client, tmp_path, monkeypatch):
    fitxer = tmp_path / "ranquing.json"
    escriure_ranquing(fitxer, [{"nom": "Eva", "temps": 50}])
    app.config["FITXER_RANQUING"] = str(fitxer)
    preparar_partida_guanyada(monkeypatch, 42 * PASSOS_PER_SEGON)
    client.post("/api/reiniciar")

    resposta = client.post("/api/ranquing", json={"nom": "   "})

    assert resposta.status_code == 400
    assert resposta.get_json() == {"error": "Nom no vàlid"}
    assert client.get("/api/ranquing").get_json() == [
        {"nom": "Eva", "temps": 50}
    ]


def test_gs27_no_es_pot_desar_sense_haver_guanyat(app, client, tmp_path):
    fitxer = tmp_path / "ranquing.json"
    escriure_ranquing(fitxer, [{"nom": "Eva", "temps": 50}])
    app.config["FITXER_RANQUING"] = str(fitxer)
    client.post("/api/reiniciar")

    resposta = client.post("/api/ranquing", json={"nom": "Anna"})

    assert resposta.status_code == 409
    assert resposta.get_json() == {"error": "No es pot desar la puntuació"}
    assert client.get("/api/ranquing").get_json() == [
        {"nom": "Eva", "temps": 50}
    ]


def test_gs28_el_ranquing_mostra_els_5_millors_temps_ordenats(
    app, client, tmp_path
):
    fitxer = tmp_path / "ranquing.json"
    escriure_ranquing(
        fitxer,
        [
            {"nom": "A", "temps": 50},
            {"nom": "B", "temps": 30},
            {"nom": "C", "temps": 45},
            {"nom": "D", "temps": 60},
            {"nom": "E", "temps": 35},
            {"nom": "F", "temps": 40},
        ],
    )
    app.config["FITXER_RANQUING"] = str(fitxer)

    resposta = client.get("/api/ranquing")

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert [entrada["temps"] for entrada in dades] == [30, 35, 40, 45, 50]


def test_gs29_el_ranquing_buit(app, client, tmp_path):
    fitxer = tmp_path / "no_existeix.json"
    app.config["FITXER_RANQUING"] = str(fitxer)

    resposta = client.get("/api/ranquing")

    assert resposta.status_code == 200
    assert resposta.get_json() == []
