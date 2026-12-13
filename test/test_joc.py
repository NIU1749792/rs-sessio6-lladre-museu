"""Tests de la lògica del joc (GS-01..)."""

from src.joc import Joc


def test_gs01_moviment_lladre():
    joc = Joc({"lladre": (100, 100), "parets": []})

    joc.pas(["ArrowRight"])

    assert joc.lladre == (104, 100)


def test_gs02_paret_bloqueja_lladre():
    joc = Joc(
        {
            "lladre": (100, 100),
            "parets": [(110, 80, 20, 40)],
        }
    )

    joc.pas(["ArrowRight"])

    assert joc.lladre == (100, 100)


def test_gs03_lladre_no_surt_del_mapa():
    joc = Joc({"lladre": (990, 400), "parets": []})

    joc.pas(["ArrowRight"])

    assert joc.lladre == (990, 400)


def test_gs04_robar_una_obra():
    joc = Joc(
        {
            "lladre": (296, 200),
            "obres": [(300, 200)],
            "sortida": (0, 0, 10, 10),
            "parets": [],
        }
    )

    joc.pas(["ArrowRight"])

    assert joc.obres[0]["robada"] is True
    assert joc.obres_robades == 1


def test_gs05_guanyar_amb_les_3_obres():
    joc = Joc(
        {
            "lladre": (30, 30),
            "obres": [(100, 100), (200, 100), (300, 100)],
            "sortida": (20, 20, 60, 60),
            "parets": [],
        }
    )
    joc.obres[0]["robada"] = True
    joc.obres[1]["robada"] = True
    joc.obres[2]["robada"] = True
    joc.obres_robades = 3

    joc.pas([])

    assert joc.resultat == "victoria"
    assert joc.missatge == "Has guanyat"


def test_gs06_arribar_a_sortida_sense_totes_les_obres():
    joc = Joc(
        {
            "lladre": (30, 30),
            "obres": [(100, 100), (200, 100), (300, 100)],
            "sortida": (20, 20, 60, 60),
            "parets": [],
        }
    )
    joc.obres[0]["robada"] = True
    joc.obres[1]["robada"] = True
    joc.obres_robades = 2

    joc.pas([])

    assert joc.resultat == "en_curs"
    assert joc.obres_robades == 2


def test_gs08_guarda_veu_lladre():
    joc = Joc(
        {
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "lladre": (580, 400),
        }
    )

    assert joc._guarda_veu_lladre() is True


def test_gs09_lladre_massa_lluny():
    joc = Joc(
        {
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "lladre": (620, 400),
        }
    )

    assert joc._guarda_veu_lladre() is False


def test_gs10_lladre_fora_angle_visio():
    joc = Joc(
        {
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "lladre": (500, 480),
        }
    )

    assert joc._guarda_veu_lladre() is False


def test_gs11_paret_tapa_la_visio():
    joc = Joc(
        {
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "parets": [(530, 380, 10, 40)],
            "lladre": (580, 400),
        }
    )

    assert joc._guarda_veu_lladre() is False


def test_gs20_paret_que_no_talla_la_visio_no_tapa_res():
    joc = Joc(
        {
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "parets": [(530, 340, 10, 40)],
            "lladre": (580, 400),
        }
    )

    assert joc._guarda_veu_lladre() is True


def test_gs21_lladre_amagat_darrere_paret_no_es_perseguit():
    joc = Joc(
        {
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "estat_guarda": "Patrullant",
            "parets": [(530, 380, 10, 40)],
            "lladre": (580, 400),
        }
    )

    joc.pas([])

    assert joc.estat_guarda == "Patrullant"
    assert joc.temps_dins_con == 0


def test_gs07_guarda_patrulla_la_seva_ruta():
    joc = Joc(
        {
            "lladre": (0, 0),
            "posicio_guarda": (500, 100),
            "ruta_guarda": [(500, 100), (600, 100)],
            "index_ruta_guarda": 1,
            "estat_guarda": "Patrullant",
            "direccio_guarda": (1, 0),
            "parets": [],
        }
    )

    joc.pas([])

    assert joc.posicio_guarda == (502, 100)


def test_gs12_guarda_comenca_a_perseguir():
    joc = Joc(
        {
            "lladre": (580, 400),
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "estat_guarda": "Patrullant",
            "ruta_guarda": [(500, 400), (600, 400)],
            "parets": [],
        }
    )

    joc.pas([])

    assert joc.estat_guarda == "Perseguint"
    assert joc.posicio_guarda == (502, 400)


def test_gs13_guarda_perd_el_lladre_despres_de_2_s():
    joc = Joc(
        {
            "lladre": (900, 700),
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "estat_guarda": "Perseguint",
            "ruta_guarda": [(300, 250), (800, 250)],
            "ultima_posicio_lladre": (900, 700),
            "temps_sense_veure": 0,
            "parets": [],
        }
    )

    for _ in range(40):
        joc.pas([])

    assert joc.estat_guarda == "Tornant"


def test_gs14_guarda_encara_no_perd_el_lladre():
    joc = Joc(
        {
            "lladre": (900, 700),
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "estat_guarda": "Perseguint",
            "ruta_guarda": [(300, 250), (800, 250)],
            "ultima_posicio_lladre": (900, 700),
            "temps_sense_veure": 0,
            "parets": [],
        }
    )

    for _ in range(30):
        joc.pas([])

    assert joc.estat_guarda == "Perseguint"


def test_gs15_guarda_torna_a_patrullar():
    joc = Joc(
        {
            "lladre": (900, 700),
            "posicio_guarda": (500, 400),
            "direccio_guarda": (0, -1),
            "estat_guarda": "Tornant",
            "ruta_guarda": [(500, 398), (800, 250)],
            "objectiu_tornada": (500, 398),
            "parets": [],
        }
    )

    joc.pas([])

    assert joc.estat_guarda == "Patrullant"


def test_gs16_guarda_torna_a_veure_lladre_mentre_torna():
    joc = Joc(
        {
            "lladre": (580, 400),
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "estat_guarda": "Tornant",
            "ruta_guarda": [(300, 250), (800, 250)],
            "objectiu_tornada": (300, 250),
            "parets": [],
        }
    )

    joc.pas([])

    assert joc.estat_guarda == "Perseguint"


def test_gs17_guarda_atrapa_el_lladre():
    joc = Joc(
        {
            "lladre": (560, 400),
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "estat_guarda": "Perseguint",
            "ultima_posicio_lladre": (560, 400),
            "temps_sense_veure": 0,
            "parets": [],
        }
    )

    for _ in range(80):
        joc.pas([])

    assert joc.resultat == "derrota"
    assert joc.missatge == "T'han atrapat"


def test_gs18_temps_dins_con_es_reinicia():
    joc = Joc(
        {
            "lladre": (560, 400),
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "estat_guarda": "Perseguint",
            "ultima_posicio_lladre": (560, 400),
            "temps_sense_veure": 0,
            "parets": [],
        }
    )

    for _ in range(60):
        joc.pas([])
    assert joc.temps_dins_con == 60

    joc.lladre = (500, 700)
    joc.pas([])
    assert joc.temps_dins_con == 0

    joc.lladre = (joc.posicio_guarda[0] + 10, joc.posicio_guarda[1])
    for _ in range(40):
        joc.pas([])

    assert joc.resultat == "en_curs"
    assert joc.temps_dins_con == 40


def test_gs19_marcador_mostra_estat_de_la_partida():
    joc = Joc(
        {
            "lladre": (900, 700),
            "posicio_guarda": (100, 100),
            "direccio_guarda": (1, 0),
            "estat_guarda": "Patrullant",
            "ruta_guarda": [(100, 100)],
            "obres": [(200, 200), (300, 300), (400, 400)],
            "sortida": (0, 0, 10, 10),
            "parets": [],
        }
    )
    joc.obres[0]["robada"] = True
    joc.obres_robades = 1

    for _ in range(600):
        joc.pas([])

    marcador = joc.a_diccionari()["marcador"]
    assert marcador["obres_text"] == "Obres: 1/3"
    assert marcador["temps_text"] == "Temps: 30 s"


def test_gs22_els_dos_guardes_es_mouen_cadascun_per_la_seva_ruta():
    joc = Joc(
        {
            "lladre": (900, 700),
            "obres": [],
            "sortida": (0, 0, 10, 10),
            "parets": [],
            "guardes": [
                {
                    "posicio": (500, 100),
                    "ruta": [(500, 100), (600, 100)],
                    "index_ruta": 1,
                    "estat": "Patrullant",
                    "direccio": (1, 0),
                },
                {
                    "posicio": (200, 500),
                    "ruta": [(200, 500), (200, 600)],
                    "index_ruta": 1,
                    "estat": "Patrullant",
                    "direccio": (0, 1),
                },
            ],
        }
    )

    joc.pas([])

    assert joc.guardes[0]["posicio"] == (502, 100)
    assert joc.guardes[1]["posicio"] == (200, 502)


def test_gs23_nomes_el_guarda_que_veu_el_lladre_el_persegueix():
    joc = Joc(
        {
            "lladre": (580, 400),
            "obres": [],
            "sortida": (0, 0, 10, 10),
            "parets": [],
            "guardes": [
                {
                    "posicio": (500, 400),
                    "ruta": [(500, 400), (600, 400)],
                    "index_ruta": 1,
                    "estat": "Patrullant",
                    "direccio": (1, 0),
                },
                {
                    "posicio": (200, 700),
                    "ruta": [(200, 700), (300, 700)],
                    "index_ruta": 1,
                    "estat": "Patrullant",
                    "direccio": (1, 0),
                },
            ],
        }
    )

    joc.pas([])

    assert joc.guardes[0]["estat"] == "Perseguint"
    assert joc.guardes[1]["estat"] == "Patrullant"


def test_gs24_temps_dins_con_compartit_entre_guardes():
    joc = Joc(
        {
            "lladre": (560, 400),
            "obres": [],
            "sortida": (0, 0, 10, 10),
            "parets": [],
            "guardes": [
                {
                    "posicio": (500, 400),
                    "ruta": [(500, 400), (600, 400)],
                    "index_ruta": 1,
                    "estat": "Perseguint",
                    "direccio": (1, 0),
                    "ultima_posicio_lladre": (560, 400),
                },
                {
                    "posicio": (200, 700),
                    "ruta": [(200, 700)],
                    "index_ruta": 0,
                    "estat": "Patrullant",
                    "direccio": (1, 0),
                },
            ],
        }
    )

    for _ in range(50):
        joc.pas([])
    assert joc.temps_dins_con == 50

    joc.lladre = (280, 700)
    for _ in range(30):
        joc.pas([])

    assert joc.resultat == "derrota"
    assert joc.missatge == "T'han atrapat"
