"""Lògica del joc El Lladre del Museu (Increment 3)."""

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


CLAUX_GUARDA_ANTIGUES = (
    "posicio_guarda",
    "ruta_guarda",
    "estat_guarda",
    "direccio_guarda",
    "index_ruta_guarda",
    "ultima_posicio_lladre",
    "temps_sense_veure",
    "objectiu_tornada",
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


def _index_ruta_inicial(posicio, ruta):
    """Retorna l'índex del punt següent de la ruta des d'una posició."""
    if not ruta:
        return 0
    for i, punt in enumerate(ruta):
        if math.hypot(posicio[0] - punt[0], posicio[1] - punt[1]) <= 2:
            return (i + 1) % len(ruta)
    return 0


class Guarda(dict):
    """Estat d'un guarda, accessible per atribut i per clau."""

    ALIES = {
        "posicio_guarda": "posicio",
        "ruta_guarda": "ruta",
        "estat_guarda": "estat",
        "direccio_guarda": "direccio",
        "index_ruta_guarda": "index_ruta",
    }

    def __getitem__(self, clau):
        return super().__getitem__(self.ALIES.get(clau, clau))

    def __setitem__(self, clau, valor):
        super().__setitem__(self.ALIES.get(clau, clau), valor)

    def get(self, clau, per_defecte=None):
        return super().get(self.ALIES.get(clau, clau), per_defecte)

    def __contains__(self, clau):
        return super().__contains__(self.ALIES.get(clau, clau))

    def __getattr__(self, nom):
        try:
            return self[nom]
        except KeyError as error:
            raise AttributeError(nom) from error

    def __setattr__(self, nom, valor):
        self[nom] = valor

    def a_diccionari(self):
        """Retorna l'estat del guarda per a l'API."""
        x, y = self["posicio"]
        return {
            "x": x,
            "y": y,
            "direccio": list(self["direccio"]),
            "estat": self["estat"],
        }


def _crear_guarda(
    posicio,
    ruta,
    estat,
    direccio,
    index_ruta,
    ultima_posicio_lladre,
    temps_sense_veure,
    objectiu_tornada,
):
    """Crea un guarda amb tots els seus camps a partir d'una configuració."""
    posicio = tuple(posicio)
    llista_ruta = [tuple(punt) for punt in ruta]
    if index_ruta is None:
        index_ruta = _index_ruta_inicial(posicio, llista_ruta)
    return Guarda(
        {
            "posicio": posicio,
            "ruta": llista_ruta,
            "estat": estat,
            "direccio": tuple(direccio),
            "index_ruta": index_ruta,
            "ultima_posicio_lladre": tuple(ultima_posicio_lladre),
            "temps_sense_veure": int(temps_sense_veure),
            "objectiu_tornada": (
                tuple(objectiu_tornada) if objectiu_tornada is not None else None
            ),
        }
    )


class Joc:
    """Gestiona l'estat i les regles d'una partida."""

    def __init__(self, configuracio=None):
        config_usuari = dict(configuracio) if configuracio else {}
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

        self.guardes = self._crear_guardes(config, config_usuari)
        self.temps_dins_con = int(config.get("temps_dins_con", 0))

        self.obres_robades = 0
        self.temps_passos = 0
        self.resultat = EN_CURS
        self.missatge = ""

    def _crear_guardes(self, config, config_usuari):
        """Crea la llista de guardes respectant les claus antigues."""
        claus_antigues = any(clau in config_usuari for clau in CLAUX_GUARDA_ANTIGUES)
        if "guardes" in config_usuari:
            dades_guardes = config_usuari["guardes"]
        elif "guardes" in config and not claus_antigues:
            dades_guardes = config["guardes"]
        else:
            return [self._crear_guarda_antic(config)]
        return [self._crear_guarda_des_de_dades(dades) for dades in dades_guardes]

    def _crear_guarda_antic(self, config):
        return _crear_guarda(
            config.get("posicio_guarda", (0, 0)),
            config.get("ruta_guarda", []),
            config.get("estat_guarda", ESTAT_PATRULLANT),
            config.get("direccio_guarda", (1, 0)),
            config.get("index_ruta_guarda"),
            config.get("ultima_posicio_lladre", self.lladre),
            config.get("temps_sense_veure", 0),
            config.get("objectiu_tornada"),
        )

    def _crear_guarda_des_de_dades(self, dades):
        if isinstance(dades, Guarda):
            return Guarda(dades)
        return _crear_guarda(
            dades.get("posicio", dades.get("posicio_guarda", (0, 0))),
            dades.get("ruta", dades.get("ruta_guarda", [])),
            dades.get("estat", dades.get("estat_guarda", ESTAT_PATRULLANT)),
            dades.get("direccio", dades.get("direccio_guarda", (1, 0))),
            dades.get("index_ruta", dades.get("index_ruta_guarda")),
            dades.get("ultima_posicio_lladre", self.lladre),
            dades.get("temps_sense_veure", 0),
            dades.get("objectiu_tornada"),
        )

    # Atributs antics: retornen o modifiquen el primer guarda.
    @property
    def posicio_guarda(self):
        return self.guardes[0]["posicio"]

    @posicio_guarda.setter
    def posicio_guarda(self, valor):
        self.guardes[0]["posicio"] = tuple(valor)

    @property
    def ruta_guarda(self):
        return self.guardes[0]["ruta"]

    @ruta_guarda.setter
    def ruta_guarda(self, valor):
        self.guardes[0]["ruta"] = [tuple(punt) for punt in valor]

    @property
    def estat_guarda(self):
        return self.guardes[0]["estat"]

    @estat_guarda.setter
    def estat_guarda(self, valor):
        self.guardes[0]["estat"] = valor

    @property
    def direccio_guarda(self):
        return self.guardes[0]["direccio"]

    @direccio_guarda.setter
    def direccio_guarda(self, valor):
        self.guardes[0]["direccio"] = tuple(valor)

    @property
    def index_ruta_guarda(self):
        return self.guardes[0]["index_ruta"]

    @index_ruta_guarda.setter
    def index_ruta_guarda(self, valor):
        self.guardes[0]["index_ruta"] = valor

    @property
    def ultima_posicio_lladre(self):
        return self.guardes[0]["ultima_posicio_lladre"]

    @ultima_posicio_lladre.setter
    def ultima_posicio_lladre(self, valor):
        self.guardes[0]["ultima_posicio_lladre"] = tuple(valor)

    @property
    def temps_sense_veure(self):
        return self.guardes[0]["temps_sense_veure"]

    @temps_sense_veure.setter
    def temps_sense_veure(self, valor):
        self.guardes[0]["temps_sense_veure"] = int(valor)

    @property
    def objectiu_tornada(self):
        return self.guardes[0]["objectiu_tornada"]

    @objectiu_tornada.setter
    def objectiu_tornada(self, valor):
        self.guardes[0]["objectiu_tornada"] = (
            tuple(valor) if valor is not None else None
        )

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

    def _normalitza_direccio(self, dx, dy, direccio_actual=None):
        if direccio_actual is None:
            direccio_actual = self.direccio_guarda
        magnitud = math.hypot(dx, dy)
        if magnitud == 0:
            return tuple(direccio_actual)
        return (dx / magnitud, dy / magnitud)

    def _punt_ruta_mes_proper(self, guarda=None):
        if guarda is None:
            guarda = self.guardes[0]
        if not guarda["ruta"]:
            return guarda["posicio"]
        return min(
            guarda["ruta"],
            key=lambda punt: self._distancia(guarda["posicio"], punt),
        )

    def _guarda_veu_lladre(self, guarda=None):
        """Retorna True si el lladre és dins el camp de visió (RF-07)."""
        if guarda is None:
            guarda = self.guardes[0]
        gx, gy = guarda["posicio"]
        lx, ly = self.lladre
        dx = lx - gx
        dy = ly - gy
        distancia = math.hypot(dx, dy)
        if distancia > RADI_VISIO:
            return False
        if distancia == 0:
            return True

        dir_x, dir_y = guarda["direccio"]
        magnitud_dir = math.hypot(dir_x, dir_y)
        if magnitud_dir == 0:
            return False

        cos_angle = (dir_x * dx + dir_y * dy) / (magnitud_dir * distancia)
        cos_angle = max(-1.0, min(1.0, cos_angle))
        angle = math.degrees(math.acos(cos_angle))
        if angle > MIG_ANGLE_VISIO:
            return False
        if PARETS_TAPEN_VISIO and _segment_toca_parets(
            guarda["posicio"], self.lladre, self.parets
        ):
            return False
        return True

    def _moure_cap_a_punt(self, guarda, punt, velocitat):
        gx, gy = guarda["posicio"]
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
            guarda["posicio"] = nova
        else:
            nx, ny = gx, gy
            nova_x = (gx + dx / distancia * pas, gy)
            if self._posicio_valida_personatge(nova_x):
                nx = nova_x[0]
            nova_y = (nx, gy + dy / distancia * pas)
            if self._posicio_valida_personatge(nova_y):
                ny = nova_y[1]
            guarda["posicio"] = (nx, ny)
        guarda["direccio"] = self._normalitza_direccio(
            dx, dy, guarda["direccio"]
        )

    def _posicio_valida_personatge(self, centre):
        return self._dins_mapa(centre) and not self._xoca_paret(centre)

    def _actualitzar_guarda(self, guarda=None):
        """Actualitza comptadors i estat d'un guarda; retorna si veu el lladre."""
        if guarda is None:
            guarda = self.guardes[0]
        veu = self._guarda_veu_lladre(guarda)
        if veu:
            guarda["ultima_posicio_lladre"] = tuple(self.lladre)
            guarda["temps_sense_veure"] = 0
        elif guarda["estat"] == ESTAT_PERSEGUINT:
            guarda["temps_sense_veure"] += 1

        if guarda["estat"] == ESTAT_PATRULLANT:
            if veu:
                guarda["estat"] = ESTAT_PERSEGUINT
        elif guarda["estat"] == ESTAT_TORNANT:
            if veu:
                guarda["estat"] = ESTAT_PERSEGUINT
        elif guarda["estat"] == ESTAT_PERSEGUINT:
            if guarda["temps_sense_veure"] >= PASSOS_PERDRE:
                guarda["estat"] = ESTAT_TORNANT
                guarda["objectiu_tornada"] = self._punt_ruta_mes_proper(guarda)
                guarda["temps_sense_veure"] = 0
        return veu

    def _comprovar_derrota(self):
        if self.temps_dins_con >= PASSOS_ATRAPAT:
            self.resultat = DERROTA
            self.missatge = MISSATGE_DERROTA
            return True
        return False

    def _moure_guarda(self, guarda=None):
        if guarda is None:
            guarda = self.guardes[0]
        if guarda["estat"] == ESTAT_PATRULLANT:
            if guarda["ruta"]:
                objectiu = guarda["ruta"][guarda["index_ruta"]]
                self._moure_cap_a_punt(guarda, objectiu, VELOCITAT_GUARDA)
                if self._distancia(guarda["posicio"], objectiu) <= 2:
                    guarda["posicio"] = tuple(objectiu)
                    guarda["index_ruta"] = (
                        guarda["index_ruta"] + 1
                    ) % len(guarda["ruta"])
        elif guarda["estat"] == ESTAT_PERSEGUINT:
            self._moure_cap_a_punt(
                guarda, guarda["ultima_posicio_lladre"], VELOCITAT_GUARDA
            )
        elif guarda["estat"] == ESTAT_TORNANT:
            objectiu = guarda["objectiu_tornada"]
            if objectiu is None:
                objectiu = self._punt_ruta_mes_proper(guarda)
            self._moure_cap_a_punt(guarda, objectiu, VELOCITAT_GUARDA)
            if self._distancia(guarda["posicio"], objectiu) <= 2:
                guarda["posicio"] = tuple(objectiu)
                guarda["estat"] = ESTAT_PATRULLANT
                # Reprendre ruta cap al punt següent d'aquest punt de la ruta.
                if objectiu in guarda["ruta"]:
                    idx = guarda["ruta"].index(objectiu)
                    guarda["index_ruta"] = (idx + 1) % len(guarda["ruta"])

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
        # 3-4. Visió, comptadors i transicions de cada guarda.
        vehicles = [self._actualitzar_guarda(guarda) for guarda in self.guardes]
        if any(vehicles):
            self.temps_dins_con += 1
        else:
            self.temps_dins_con = 0
        # 5. Comprovar la derrota.
        if self._comprovar_derrota():
            return self.a_diccionari()
        # 6. Moure cada guarda segons el seu estat nou.
        for guarda in self.guardes:
            self._moure_guarda(guarda)
        # 7. Temps
        self.temps_passos += 1
        return self.a_diccionari()

    def a_diccionari(self):
        """Retorna l'estat complet de la partida en un diccionari."""
        guardes = [guarda.a_diccionari() for guarda in self.guardes]
        return {
            "lladre": {"x": self.lladre[0], "y": self.lladre[1]},
            "guarda": guardes[0] if guardes else None,
            "guardes": guardes,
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
