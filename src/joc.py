"""Lògica del joc El Lladre del Museu (Increment 1)."""

import math

try:
    from nivell import (
        EN_CURS,
        MAPA_ALCADA,
        MAPA_AMPLADA,
        MIDA_OBRA,
        MIDA_PERSONATGE,
        MIG_ANGLE_VISIO,
        MISSATGE_VICTORIA,
        NIVELL,
        RADI_VISIO,
        VELOCITAT_LLADRE,
        VICTORIA,
    )
except ModuleNotFoundError:
    from src.nivell import (
        EN_CURS,
        MAPA_ALCADA,
        MAPA_AMPLADA,
        MIDA_OBRA,
        MIDA_PERSONATGE,
        MIG_ANGLE_VISIO,
        MISSATGE_VICTORIA,
        NIVELL,
        RADI_VISIO,
        VELOCITAT_LLADRE,
        VICTORIA,
    )


def _rectangles_se_solapen(rect_a, rect_b):
    """Retorna True si dos rectangles (x, y, amplada, alçada) se solapen."""
    ax, ay, aw, ah = rect_a
    bx, by, bw, bh = rect_b
    return not (ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay)


def _quadrat_centre(centre, mida):
    """Retorna el rectangle (x, y, amplada, alçada) d'un quadrat pel seu centre."""
    cx, cy = centre
    meitat = mida / 2
    return (cx - meitat, cy - meitat, mida, mida)


class Joc:
    """Gestiona l'estat i les regles d'una partida."""

    def __init__(self, configuracio=None):
        config = dict(NIVELL)
        if configuracio:
            config.update(configuracio)

        self.mapa_amplada = config.get("mapa_amplada", MAPA_AMPLADA)
        self.mapa_alcada = config.get("mapa_alcada", MAPA_ALCADA)
        self.mida_personatge = config.get("mida_personatge", MIDA_PERSONATGE)
        self.mida_obra = config.get("mida_obra", MIDA_OBRA)
        self.velocitat_lladre = config.get("velocitat_lladre", VELOCITAT_LLADRE)

        self.lladre = tuple(config["lladre"])
        self.sortida = tuple(config["sortida"])
        self.parets = [tuple(paret) for paret in config.get("parets", [])]
        self.obres = [
            {"posicio": tuple(posicio), "robada": False}
            for posicio in config.get("obres", [])
        ]

        self.posicio_guarda = tuple(config.get("posicio_guarda", (0, 0)))
        self.ruta_guarda = [tuple(punt) for punt in config.get("ruta_guarda", [])]
        self.estat_guarda = config.get("estat_guarda", "Patrullant")
        direccio = config.get("direccio_guarda", self.posicio_guarda)
        self.direccio_guarda = tuple(direccio)

        self.obres_robades = 0
        self.temps_passos = 0
        self.resultat = EN_CURS
        self.missatge = ""

    def _dins_mapa(self, centre):
        cx, cy = centre
        meitat = self.mida_personatge / 2
        return (
            cx - meitat >= 0
            and cy - meitat >= 0
            and cx + meitat <= self.mapa_amplada
            and cy + meitat <= self.mapa_alcada
        )

    def _xoca_paret(self, centre):
        rect_lladre = _quadrat_centre(centre, self.mida_personatge)
        return any(_rectangles_se_solapen(rect_lladre, paret) for paret in self.parets)

    def _posicio_valida(self, centre):
        return self._dins_mapa(centre) and not self._xoca_paret(centre)

    def _moure_lladre(self, tecles):
        dx = 0
        dy = 0
        if "ArrowLeft" in tecles:
            dx -= self.velocitat_lladre
        if "ArrowRight" in tecles:
            dx += self.velocitat_lladre
        if "ArrowUp" in tecles:
            dy -= self.velocitat_lladre
        if "ArrowDown" in tecles:
            dy += self.velocitat_lladre

        cx, cy = self.lladre
        nova = (cx + dx, cy + dy)
        if self._posicio_valida(nova):
            self.lladre = nova
            return

        # Prova eixos per separat per permetre lliscar (no trenca el cas simple).
        if dx != 0:
            nova_x = (cx + dx, cy)
            if self._posicio_valida(nova_x):
                cx = nova_x[0]
        if dy != 0:
            nova_y = (cx, cy + dy)
            if self._posicio_valida(nova_y):
                cy = nova_y[1]
        self.lladre = (cx, cy)

    def _recollir_obres(self):
        rect_lladre = _quadrat_centre(self.lladre, self.mida_personatge)
        for obra in self.obres:
            if obra["robada"]:
                continue
            rect_obra = _quadrat_centre(obra["posicio"], self.mida_obra)
            if _rectangles_se_solapen(rect_lladre, rect_obra):
                obra["robada"] = True
                self.obres_robades += 1

    def _a_sortida(self):
        rect_lladre = _quadrat_centre(self.lladre, self.mida_personatge)
        return _rectangles_se_solapen(rect_lladre, self.sortida)

    def _comprovar_sortida(self):
        if not self._a_sortida():
            return False
        if self.obres_robades == len(self.obres):
            self.resultat = VICTORIA
            self.missatge = MISSATGE_VICTORIA
            return True
        return False

    def _guarda_veu_lladre(self):
        """Retorna True si el lladre és dins el camp de visió (RF-07)."""
        gx, gy = self.posicio_guarda
        lx, ly = self.lladre
        dx = lx - gx
        dy = ly - gy
        distancia = math.hypot(dx, dy)
        if distancia > RADI_VISIO:
            return False
        if distancia == 0:
            return True

        dir_x, dir_y = self.direccio_guarda
        magnitud_dir = math.hypot(dir_x, dir_y)
        if magnitud_dir == 0:
            return False

        cos_angle = (dir_x * dx + dir_y * dy) / (magnitud_dir * distancia)
        cos_angle = max(-1.0, min(1.0, cos_angle))
        angle = math.degrees(math.acos(cos_angle))
        return angle <= MIG_ANGLE_VISIO

    def pas(self, tecles=None):
        """Executa un pas de joc (0,05 s)."""
        if tecles is None:
            tecles = []
        if self.resultat != EN_CURS:
            return self.a_diccionari()

        self._moure_lladre(tecles)
        self._recollir_obres()
        if self._comprovar_sortida():
            self.temps_passos += 1
            return self.a_diccionari()
        self.temps_passos += 1
        return self.a_diccionari()

    def a_diccionari(self):
        """Retorna l'estat complet de la partida en un diccionari."""
        return {
            "lladre": {"x": self.lladre[0], "y": self.lladre[1]},
            "guarda": {
                "x": self.posicio_guarda[0],
                "y": self.posicio_guarda[1],
                "direccio": list(self.direccio_guarda),
                "estat": self.estat_guarda,
            },
            "obres": [
                {
                    "x": obra["posicio"][0],
                    "y": obra["posicio"][1],
                    "robada": obra["robada"],
                }
                for obra in self.obres
            ],
            "parets": [list(paret) for paret in self.parets],
            "sortida": list(self.sortida),
            "marcador": {
                "obres_robades": self.obres_robades,
                "total_obres": len(self.obres),
                "temps_passos": self.temps_passos,
                "temps_segons": self.temps_passos / 20,
            },
            "resultat": self.resultat,
            "missatge": self.missatge,
        }
