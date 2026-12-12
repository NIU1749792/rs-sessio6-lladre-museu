"""Lògica del joc El Lladre del Museu (Increment 1)."""

import math

try:
    from nivell import (
        DERROTA,
        EN_CURS,
        ESTAT_PATRULLANT,
        ESTAT_PERSEGUINT,
        ESTAT_TORNANT,
        MAPA_ALCADA,
        MAPA_AMPLADA,
        MIDA_OBRA,
        MIDA_PERSONATGE,
        MIG_ANGLE_VISIO,
        MISSATGE_DERROTA,
        MISSATGE_VICTORIA,
        NIVELL,
        PARETS_TAPEN_VISIO,
        PASSOS_ATRAPAT,
        PASSOS_PER_SEGON,
        PASSOS_PERDRE,
        RADI_VISIO,
        VELOCITAT_GUARDA,
        VELOCITAT_LLADRE,
        VICTORIA,
    )
except ModuleNotFoundError:
    from src.nivell import (
        DERROTA,
        EN_CURS,
        ESTAT_PATRULLANT,
        ESTAT_PERSEGUINT,
        ESTAT_TORNANT,
        MAPA_ALCADA,
        MAPA_AMPLADA,
        MIDA_OBRA,
        MIDA_PERSONATGE,
        MIG_ANGLE_VISIO,
        MISSATGE_DERROTA,
        MISSATGE_VICTORIA,
        NIVELL,
        PARETS_TAPEN_VISIO,
        PASSOS_ATRAPAT,
        PASSOS_PER_SEGON,
        PASSOS_PERDRE,
        RADI_VISIO,
        VELOCITAT_GUARDA,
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


def _segment_toca_rectangle(inici, fi, rectangle):
    """Retorna True si el segment inici-fi toca o travessa el rectangle."""
    x_min, y_min, amplada, alcada = rectangle
    x_max = x_min + amplada
    y_max = y_min + alcada
    x1, y1 = inici
    x2, y2 = fi
    dx = x2 - x1
    dy = y2 - y1

    u1 = 0.0
    u2 = 1.0
    for p, q in (
        (-dx, x1 - x_min),
        (dx, x_max - x1),
        (-dy, y1 - y_min),
        (dy, y_max - y1),
    ):
        if p == 0:
            if q < 0:
                return False
            continue
        r = q / p
        if p < 0:
            if r > u2:
                return False
            if r > u1:
                u1 = r
        else:
            if r < u1:
                return False
            if r < u2:
                u2 = r
    return True


def _segment_toca_parets(inici, fi, parets):
    """Retorna True si alguna paret talla el segment de visió."""
    return any(_segment_toca_rectangle(inici, fi, paret) for paret in parets)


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
        self.estat_guarda = config.get("estat_guarda", ESTAT_PATRULLANT)
        direccio = config.get("direccio_guarda", (1, 0))
        self.direccio_guarda = tuple(direccio)
        self.index_ruta_guarda = config.get("index_ruta_guarda", self._index_ruta_inicial())
        self.ultima_posicio_lladre = tuple(config.get("ultima_posicio_lladre", self.lladre))
        self.temps_dins_con = int(config.get("temps_dins_con", 0))
        self.temps_sense_veure = int(config.get("temps_sense_veure", 0))
        if "objectiu_tornada" in config:
            self.objectiu_tornada = tuple(config["objectiu_tornada"])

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

    def _distancia(self, a, b):
        return math.hypot(b[0] - a[0], b[1] - a[1])

    def _normalitza_direccio(self, dx, dy):
        magnitud = math.hypot(dx, dy)
        if magnitud == 0:
            return self.direccio_guarda
        return (dx / magnitud, dy / magnitud)

    def _index_ruta_inicial(self):
        if not self.ruta_guarda:
            return 0
        for i, punt in enumerate(self.ruta_guarda):
            if self._distancia(self.posicio_guarda, punt) <= 2:
                return (i + 1) % len(self.ruta_guarda)
        return 0

    def _punt_ruta_mes_proper(self):
        if not self.ruta_guarda:
            return self.posicio_guarda
        return min(self.ruta_guarda, key=lambda p: self._distancia(self.posicio_guarda, p))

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
        if angle > MIG_ANGLE_VISIO:
            return False
        if PARETS_TAPEN_VISIO and _segment_toca_parets(
            self.posicio_guarda, self.lladre, self.parets
        ):
            return False
        return True

    def _moure_cap_a_punt(self, punt, velocitat):
        gx, gy = self.posicio_guarda
        px, py = punt
        dx = px - gx
        dy = py - gy
        distancia = math.hypot(dx, dy)
        if distancia == 0:
            return
        pas = min(velocitat, distancia)
        nova = (gx + dx / distancia * pas, gy + dy / distancia * pas)
        # El guarda no travessa parets: prova eixos per separat (com el lladre).
        if self._posicio_valida_personatge(nova):
            self.posicio_guarda = nova
        else:
            nx, ny = gx, gy
            nova_x = (gx + dx / distancia * pas, gy)
            if self._posicio_valida_personatge(nova_x):
                nx = nova_x[0]
            nova_y = (nx, gy + dy / distancia * pas)
            if self._posicio_valida_personatge(nova_y):
                ny = nova_y[1]
            self.posicio_guarda = (nx, ny)
        self.direccio_guarda = self._normalitza_direccio(dx, dy)

    def _posicio_valida_personatge(self, centre):
        return self._dins_mapa(centre) and not self._xoca_paret(centre)

    def _actualitzar_guarda(self):
        veu = self._guarda_veu_lladre()
        if veu:
            self.temps_dins_con += 1
            self.ultima_posicio_lladre = tuple(self.lladre)
            self.temps_sense_veure = 0
        else:
            self.temps_dins_con = 0
            if self.estat_guarda == ESTAT_PERSEGUINT:
                self.temps_sense_veure += 1

        if self.estat_guarda == ESTAT_PATRULLANT:
            if veu:
                self.estat_guarda = ESTAT_PERSEGUINT
        elif self.estat_guarda == ESTAT_TORNANT:
            if veu:
                self.estat_guarda = ESTAT_PERSEGUINT
        elif self.estat_guarda == ESTAT_PERSEGUINT:
            if self.temps_sense_veure >= PASSOS_PERDRE:
                self.estat_guarda = ESTAT_TORNANT
                self.objectiu_tornada = self._punt_ruta_mes_proper()
                self.temps_sense_veure = 0

    def _comprovar_derrota(self):
        if self.temps_dins_con >= PASSOS_ATRAPAT:
            self.resultat = DERROTA
            self.missatge = MISSATGE_DERROTA
            return True
        return False

    def _moure_guarda(self):
        if self.estat_guarda == ESTAT_PATRULLANT:
            if self.ruta_guarda:
                objectiu = self.ruta_guarda[self.index_ruta_guarda]
                self._moure_cap_a_punt(objectiu, VELOCITAT_GUARDA)
                if self._distancia(self.posicio_guarda, objectiu) <= 2:
                    self.posicio_guarda = tuple(objectiu)
                    self.index_ruta_guarda = (self.index_ruta_guarda + 1) % len(self.ruta_guarda)
        elif self.estat_guarda == ESTAT_PERSEGUINT:
            self._moure_cap_a_punt(self.ultima_posicio_lladre, VELOCITAT_GUARDA)
        elif self.estat_guarda == ESTAT_TORNANT:
            objectiu = getattr(self, "objectiu_tornada", self._punt_ruta_mes_proper())
            self._moure_cap_a_punt(objectiu, VELOCITAT_GUARDA)
            if self._distancia(self.posicio_guarda, objectiu) <= 2:
                self.posicio_guarda = tuple(objectiu)
                self.estat_guarda = ESTAT_PATRULLANT
                # Reprendre ruta cap al punt següent d'aquest punt de la ruta.
                if objectiu in self.ruta_guarda:
                    idx = self.ruta_guarda.index(objectiu)
                    self.index_ruta_guarda = (idx + 1) % len(self.ruta_guarda)

    def pas(self, tecles=None):
        """Executa un pas de joc (0,05 s)."""
        if tecles is None:
            tecles = []
        if self.resultat != EN_CURS:
            return self.a_diccionari()

        # 1. Moure el lladre
        self._moure_lladre(tecles)
        # 2. Obres i sortida
        self._recollir_obres()
        if self._comprovar_sortida():
            return self.a_diccionari()
        # 3-4. Visió, comptadors i transicions del guarda.
        self._actualitzar_guarda()
        # 5. Comprovar la derrota.
        if self._comprovar_derrota():
            return self.a_diccionari()
        # 6. Moure el guarda segons el seu estat nou.
        self._moure_guarda()
        # 7. Temps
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
                "temps_segons": self.temps_passos / PASSOS_PER_SEGON,
                "obres_text": f"Obres: {self.obres_robades}/{len(self.obres)}",
                "temps_text": f"Temps: {self.temps_passos // PASSOS_PER_SEGON} s",
            },
            "resultat": self.resultat,
            "missatge": self.missatge,
        }
