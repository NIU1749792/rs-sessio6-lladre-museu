"""Tests de l'API Flask (pytest-flask)."""


def test_api_reiniciar_retorna_estat_inicial(client):
    resposta = client.post("/api/reiniciar")

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["resultat"] == "en_curs"
    assert dades["marcador"]["obres_robades"] == 0
    assert dades["marcador"]["total_obres"] == 3
    assert dades["marcador"]["temps_passos"] == 0
    assert "lladre" in dades
    assert "guarda" in dades
    assert "obres" in dades
    assert "parets" in dades
    assert "sortida" in dades


def test_api_pas_mou_lladre_i_incrementa_temps(client):
    client.post("/api/reiniciar")

    resposta = client.post("/api/pas", json={"tecles": ["ArrowRight"]})

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["lladre"]["x"] == 64
    assert dades["lladre"]["y"] == 740
    assert dades["marcador"]["temps_passos"] == 1


def test_api_pas_sense_cos_no_falla(client):
    client.post("/api/reiniciar")

    resposta = client.post("/api/pas")

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["resultat"] == "en_curs"
    assert dades["marcador"]["temps_passos"] == 1


def test_api_pas_executa_passos_segons_temps_real(client, monkeypatch):
    import src.app as modul_app

    class RellotgeFals:
        def __init__(self):
            self.ara = 1000.0

        def monotonic(self):
            return self.ara

    rellotge = RellotgeFals()
    monkeypatch.setattr(modul_app, "time", rellotge)

    client.post("/api/reiniciar")

    rellotge.ara += 0.2
    resposta = client.post("/api/pas", json={"tecles": ["ArrowRight"]})

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["marcador"]["temps_passos"] == 4
    assert dades["lladre"]["x"] == 76
    assert dades["lladre"]["y"] == 740


def test_api_pas_conserva_fraccio_temps_entre_peticions(client, monkeypatch):
    import src.app as modul_app

    class RellotgeFals:
        def __init__(self):
            self.ara = 1000.0

        def monotonic(self):
            return self.ara

    rellotge = RellotgeFals()
    monkeypatch.setattr(modul_app, "time", rellotge)

    client.post("/api/reiniciar")

    rellotge.ara += 0.07
    primera = client.post("/api/pas", json={"tecles": ["ArrowRight"]})
    assert primera.get_json()["marcador"]["temps_passos"] == 1

    rellotge.ara += 0.07
    segona = client.post("/api/pas", json={"tecles": ["ArrowRight"]})
    assert segona.get_json()["marcador"]["temps_passos"] == 2


def test_api_get_index_retorna_html(client):
    resposta = client.get("/")

    assert resposta.status_code == 200
    assert b"<canvas" in resposta.data
