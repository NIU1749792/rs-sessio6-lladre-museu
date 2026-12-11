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
