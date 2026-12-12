# TASKS.md - El Lladre del Museu

## Increment 1: MVP - Un nivell, un guarda, victòria i derrota (v1.0)
Objectiu: Tenir el joc jugable al navegador, amb tota la lògica a Flask i provada amb pytest.
Dependències: les tasques s'han d'executar en l'ordre indicat (1.1 → 1.10).

### Tasques d'Execució:
- [x] Tasca 1.1: Crear l'estructura de directoris (`src/`, `src/templates/`, `src/static/`, `test/`) i `src/nivell.py` amb els paràmetres i el nivell dels apartats 1.1 i 1.2 de `SPECIFICATIONS.md`.
- [x] Tasca 1.2: Crear a `src/joc.py` la classe del joc amb una configuració opcional, el mètode `pas(tecles)` i el mètode `a_diccionari()`, i implementar el moviment del lladre amb les col·lisions amb parets i vores del mapa. (RF-01, RF-02)
- [x] Tasca 1.3: Crear `test/test_joc.py` amb els tests dels escenaris GS-01, GS-02 i GS-03 i verificar que passen.
- [x] Tasca 1.4: Implementar robar obres i arribar a la sortida (victòria o continuar), i afegir els tests GS-04, GS-05 i GS-06. (RF-03, RF-04, RF-05)
- [x] Tasca 1.5: Implementar el càlcul del camp de visió del guarda (distància i angle, sense tenir en compte les parets), i afegir els tests GS-08, GS-09, GS-10 i GS-11. (RF-07)
- [x] Tasca 1.6: Implementar la màquina d'estats del guarda (Patrullant, Perseguint i Tornant) segons el diagrama de l'apartat 3.1 i l'ordre del pas de joc de l'apartat 1.3, i afegir els tests GS-07, GS-12, GS-13, GS-14, GS-15 i GS-16. (RF-06, RF-09, RF-10, RF-11)
- [x] Tasca 1.7: Implementar la derrota (80 passos seguits dins el con, amb reinici del comptador) i el temps de partida del marcador, i afegir els tests GS-17, GS-18 i GS-19. (RF-12, RF-13, RF-14)
- [x] Tasca 1.8: Crear `src/app.py` amb `GET /`, `POST /api/reiniciar` i `POST /api/pas`, i `test/conftest.py` i `test/test_api.py` amb tests de pytest-flask per a les tres rutes. (RNF-02)
- [x] Tasca 1.9: Crear `src/templates/index.html` i `src/static/joc.js`: captura de les fletxes, crida a `/api/pas` cada 50 ms, dibuix del mapa, les parets, la sortida, les obres, el lladre, el guarda amb el seu con de visió, el marcador i els missatges de final. (RF-08, RF-14, RNF-01, RNF-03)
- [x] Tasca 1.10: Executar `python3 -m pytest test`, verificar que passen tots els tests (GS-01..GS-19 i els de l'API) i comprovar que l'aplicació arrenca amb `python3 src/app.py`.

## Increment 2: Parets que tapen la visió i moviment fluid (v2.0)
Objectiu: Que el lladre es pugui amagar darrere les parets i que el joc es vegi fluid al navegador.
Dependències: les tasques s'han d'executar en l'ordre indicat (2.1 → 2.5).

### 2.A Parets que tapen la visió
- [x] Tasca 2.1: Afegir a `src/joc.py` una funció que comprovi si el segment entre el centre del guarda i el centre del lladre toca o travessa algun rectangle de paret, fer-la servir dins del càlcul de visió i posar `PARETS_TAPEN_VISIO = True` a `src/nivell.py`. (RF-07 [v2.0])
- [x] Tasca 2.2: Adaptar el test GS-11 a la versió [v2.0] (la paret tapa la visió), afegir els tests GS-20 i GS-21 a `test/test_joc.py` i verificar que passen tots els tests.

### 2.B Moviment fluid
- [x] Tasca 2.3: Modificar `src/static/joc.js` perquè dibuixi amb `requestAnimationFrame` i interpoli linealment les posicions del lladre i del guarda entre els dos últims estats rebuts de `/api/pas`, sense canviar el bucle de peticions ni calcular cap regla del joc. (RNF-06)

### 2.B' Ritme real del joc
- [x] Tasca 2.3b: A `src/app.py`, a cada `POST /api/pas`, executar el nombre de passos que toquen segons el temps real transcorregut des de `/api/reiniciar` (20 passos per segon; com a mínim 1 i com a màxim 10 per petició), fent servir `time.monotonic()`. Afegir a `test/test_api.py` un test que, simulant el temps amb `monkeypatch`, comprovi que si han passat 0,2 s des de l'últim pas s'executen 4 passos. La lògica de `src/joc.py` no canvia. (RNF-01 [v2.0])

### 2.C Validació
- [ ] Tasca 2.4: Executar `python3 -m pytest test` i verificar que passen tots els tests (GS-01..GS-21 i els de l'API).
- [ ] Tasca 2.5: Comprovar que l'aplicació arrenca amb `python3 src/app.py` i que `instruccions.txt` continua sent correcte; si cal, indicar quins canvis caldria fer-hi (sense modificar-lo).
