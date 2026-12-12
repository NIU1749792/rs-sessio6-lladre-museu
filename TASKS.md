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
- [ ] Tasca 1.9: Crear `src/templates/index.html` i `src/static/joc.js`: captura de les fletxes, crida a `/api/pas` cada 50 ms, dibuix del mapa, les parets, la sortida, les obres, el lladre, el guarda amb el seu con de visió, el marcador i els missatges de final. (RF-08, RF-14, RNF-01, RNF-03)
- [ ] Tasca 1.10: Executar `python3 -m pytest test`, verificar que passen tots els tests (GS-01..GS-19 i els de l'API) i comprovar que l'aplicació arrenca amb `python3 src/app.py`.

## Increment 2: Funcionalitats avançades (v2.0)
Objectiu: Les parets tapen la visió del guarda, hi ha més guardes i un rànquing de puntuacions.

### Tasques d'Execució:
- Es definiran quan l'Increment 1 estigui acabat i s'hagi actualitzat `SPECIFICATIONS.md` a la v2.0.
