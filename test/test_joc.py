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


def test_gs11_parets_no_tapen_visio_increment1():
    joc = Joc(
        {
            "posicio_guarda": (500, 400),
            "direccio_guarda": (1, 0),
            "parets": [(530, 380, 10, 40)],
            "lladre": (580, 400),
        }
    )

    assert joc._guarda_veu_lladre() is True
