"""Tests del nivell per defecte del museu (GS-30..GS-32)."""

from collections import deque

from src.joc import Joc, _quadrat_centre, _rectangles_se_solapen
from src.nivell import ESTAT_PATRULLANT


def _posicions_a_comprovar(joc):
    posicions = [("lladre", joc.lladre)]
    for index, obra in enumerate(joc.obres):
        posicions.append((f"obra {index + 1}", obra["posicio"]))
    for index, guarda in enumerate(joc.guardes):
        for numero, punt in enumerate(guarda["ruta"], start=1):
            posicions.append(
                (f"guarda {index + 1}, punt {numero} de la ruta", punt)
            )
    return posicions


def _posicions_abastables(joc):
    inici = joc.lladre
    visitades = {inici}
    pendents = deque([inici])
    moviments = ((4, 0), (-4, 0), (0, 4), (0, -4))
    while pendents:
        x, y = pendents.popleft()
        for dx, dy in moviments:
            nova = (x + dx, y + dy)
            if nova in visitades or not joc._posicio_valida(nova):
                continue
            visitades.add(nova)
            pendents.append(nova)
    return visitades


def _toca_quadrat(posicio, rectangle, mida):
    return _rectangles_se_solapen(
        _quadrat_centre(posicio, mida), rectangle
    )


def test_gs30_cap_element_del_nivell_dins_una_paret():
    joc = Joc()

    for descripcio, posicio in _posicions_a_comprovar(joc):
        assert joc._dins_mapa(posicio), f"{descripcio} fora del mapa"
        assert not joc._xoca_paret(posicio), f"{descripcio} dins una paret"


def test_gs31_totes_les_obres_i_la_sortida_accessibles():
    joc = Joc()
    abastables = _posicions_abastables(joc)

    for index, obra in enumerate(joc.obres):
        rectangle = _quadrat_centre(obra["posicio"], joc.mida_obra)
        assert any(
            _toca_quadrat(posicio, rectangle, joc.mida_personatge)
            for posicio in abastables
        ), f"no es pot tocar l'obra {index + 1}"

    assert any(
        _toca_quadrat(posicio, joc.sortida, joc.mida_personatge)
        for posicio in abastables
    ), "no es pot arribar a la sortida"


def test_gs32_cada_guarda_pot_fer_la_seva_ruta_sencera():
    joc = Joc()
    assert not any(joc._guarda_veu_lladre(guarda) for guarda in joc.guardes)

    punts_visitats = [set() for _ in joc.guardes]
    estats_vistos = [set() for _ in joc.guardes]

    for _ in range(1000):
        joc.pas([])
        for index, guarda in enumerate(joc.guardes):
            estats_vistos[index].add(guarda["estat"])
            if guarda["posicio"] in guarda["ruta"]:
                punts_visitats[index].add(tuple(guarda["posicio"]))

    for index, guarda in enumerate(joc.guardes):
        assert punts_visitats[index] == set(guarda["ruta"]), (
            f"el guarda {index + 1} no ha passat per tots els punts"
        )
        assert estats_vistos[index] == {ESTAT_PATRULLANT}, (
            f"el guarda {index + 1} ha canviat d'estat"
        )
