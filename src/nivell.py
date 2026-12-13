"""Constants i nivell fix de l'Increment 4 del joc El Lladre del Museu.

Recull els paràmetres de l'apartat 1.1 i el nivell de l'apartat 1.2 de
``SPECIFICATIONS.md``. Les posicions són el centre del quadrat de 20 x 20 px.
"""

# Paràmetres del joc (apartat 1.1)
MAPA_AMPLADA = 1000
MAPA_ALCADA = 800

PASSOS_PER_SEGON = 20
SEGONS_PER_PAS = 1 / PASSOS_PER_SEGON

MIDA_PERSONATGE = 20
MIDA_OBRA = 20

VELOCITAT_LLADRE = 4
VELOCITAT_GUARDA = 2

NOMBRE_OBRES = 3
NOMBRE_GUARDES = 2

RADI_VISIO = 100
ANGLE_VISIO = 90
MIG_ANGLE_VISIO = ANGLE_VISIO / 2

# A l'Increment 2 les parets tapen la visió del guarda.
PARETS_TAPEN_VISIO = True

# 4 s seguits dins el con = 80 passos.
PASSOS_ATRAPAT = 4 * PASSOS_PER_SEGON

# 2 s seguits sense veure el lladre = 40 passos.
PASSOS_PERDRE = 2 * PASSOS_PER_SEGON

# Estats del guarda
ESTAT_PATRULLANT = "Patrullant"
ESTAT_PERSEGUINT = "Perseguint"
ESTAT_TORNANT = "Tornant"

# Resultats de la partida
EN_CURS = "en_curs"
VICTORIA = "victoria"
DERROTA = "derrota"

# Missatges que veu el jugador
MISSATGE_VICTORIA = "Has guanyat"
MISSATGE_DERROTA = "T'han atrapat"

# Nivell de l'Increment 4 (apartat 1.2)
POSICIO_LLADRE = (60, 740)

SORTIDA = (20, 20, 60, 60)

OBRES = [
    (500, 400),
    (900, 150),
    (850, 650),
]

PARETS = [
    (330, 0, 20, 300),
    (330, 380, 20, 180),
    (330, 640, 20, 160),
    (0, 420, 140, 20),
    (220, 420, 110, 20),
    (650, 0, 20, 100),
    (650, 180, 20, 240),
    (650, 500, 20, 300),
    (670, 300, 150, 20),
    (900, 300, 100, 20),
    (470, 200, 60, 20),
    (760, 560, 20, 120),
    (150, 600, 60, 20),
]

RUTA_GUARDA = [
    (400, 100),
    (600, 100),
    (600, 700),
    (400, 700),
]

POSICIO_GUARDA = (400, 100)
ESTAT_INICIAL_GUARDA = ESTAT_PATRULLANT
# Vector de direcció: mira cap a (600, 100) des de (400, 100).
DIRECCIO_INICIAL_GUARDA = (1, 0)

RUTA_GUARDA_2 = [
    (720, 60),
    (960, 60),
    (960, 240),
    (720, 240),
]

POSICIO_GUARDA_2 = (720, 60)
ESTAT_INICIAL_GUARDA_2 = ESTAT_PATRULLANT
# Vector de direcció: mira cap a (960, 60) des de (720, 60).
DIRECCIO_INICIAL_GUARDA_2 = (1, 0)

GUARDES = [
    {
        "posicio": POSICIO_GUARDA,
        "ruta": RUTA_GUARDA,
        "estat": ESTAT_INICIAL_GUARDA,
        "direccio": DIRECCIO_INICIAL_GUARDA,
    },
    {
        "posicio": POSICIO_GUARDA_2,
        "ruta": RUTA_GUARDA_2,
        "estat": ESTAT_INICIAL_GUARDA_2,
        "direccio": DIRECCIO_INICIAL_GUARDA_2,
    },
]

NIVELL = {
    "lladre": POSICIO_LLADRE,
    "sortida": SORTIDA,
    "obres": OBRES,
    "parets": PARETS,
    "guardes": GUARDES,
    "ruta_guarda": RUTA_GUARDA,
    "posicio_guarda": POSICIO_GUARDA,
    "estat_guarda": ESTAT_INICIAL_GUARDA,
    "direccio_guarda": DIRECCIO_INICIAL_GUARDA,
}
