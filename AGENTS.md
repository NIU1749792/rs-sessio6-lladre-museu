# AGENTS.md — Directives per a OpenCode

## Entorn i Stack Tècnic
- Llenguatge del servidor: Python 3.11+ amb Flask (només les llibreries de `requirements.txt`: Flask, pytest i pytest-flask).
- Llenguatge del client: JavaScript vanilla i Canvas 2D, sense llibreries de jocs (res de Phaser, p5.js, etc.) ni frameworks de frontend.
- Arquitectura: tota la lògica del joc és a Python (`src/joc.py`). El JavaScript només captura les tecles, crida l'API i dibuixa l'estat que rep (RNF-02, RNF-03).
- Sense base de dades. L'estat de la partida es guarda en memòria al servidor (una sola partida).

## Estructura del Repositori
- `src/nivell.py` → constants del joc i del nivell (apartats 1.1 i 1.2 de `SPECIFICATIONS.md`).
- `src/joc.py` → lògica del joc: lladre, obres, parets, sortida, guarda i màquina d'estats.
- `src/app.py` → servidor Flask i API (`GET /`, `POST /api/reiniciar`, `POST /api/pas`).
- `src/templates/index.html` → pàgina amb el Canvas.
- `src/static/joc.js` → captura de tecles, bucle de 50 ms i dibuix.
- `test/` → proves amb pytest (`conftest.py`, `test_joc.py`, `test_api.py`).

## Comandes de Desenvolupament
- Executar l'aplicació: `python3 src/app.py` (servidor a `http://localhost:5000`).
- Executar tots els tests: `python3 -m pytest test`
- Executar un fitxer de tests: `python3 -m pytest test/test_joc.py`

## Convencions de Codi
- Estil: PEP8.
- Idioma del codi i comentaris: català (noms de variables, funcions i classes). No afegeixis àlies ni noms en anglès.
- Els missatges que veu el jugador han de coincidir literalment amb els de `SPECIFICATIONS.md` ("Has guanyat", "T'han atrapat", "Obres: X/3", "Temps: N s").
- Els temps es compten en **passos enters** (1 pas = 0,05 s), no amb nombres decimals: 2 s = 40 passos, 4 s = 80 passos.
- La classe del joc s'ha de poder crear amb una configuració pròpia (posicions del lladre, del guarda, obres, parets, sortida i ruta) perquè els tests puguin preparar cada escenari. Sense configuració, fa servir el nivell de `src/nivell.py`.
- El servidor Flask s'arrenca amb `host="0.0.0.0"` i `port=5000`, perquè funcioni dins del contenidor.

## Convencions de Test
- Cada escenari Gherkin (GS-xx) de `SPECIFICATIONS.md` ha de tenir com a mínim un test amb el seu identificador al nom (ex. `test_gs01_moviment_lladre`).
- Els tests de la lògica criden directament `src/joc.py`, sense Flask ni navegador (RNF-04).
- La interpolació del navegador (RNF-06) només afecta el dibuix: no pot canviar l'estat del joc ni la freqüència de peticions a `/api/pas`.
- Els tests de l'API fan servir pytest-flask, amb la fixture `app` definida a `test/conftest.py`.

## Regles de Gestió de Tasques (`TASKS.md`)
1. Llegeix `TASKS.md` i identifica la següent tasca amb estat `[ ]`.
2. Canvia l'estat de la tasca actual a `[/]` abans d'iniciar la codificació.
3. Executa ÚNICAMENT una sola tasca per torn (encara que la següent sigui només de validació).
4. Verifica que el codi compleixi els requisits i escenaris Gherkin de `SPECIFICATIONS.md`.
5. Quan estigui completada i verificada, canvia l'estat a `[x]`.
6. Atura't i demana confirmació a l'usuari abans de passar a la següent tasca.

## Restriccions de Desenvolupament (Límits)
- No instal·lis cap llibreria externa que no sigui a `requirements.txt`.
- Només pots crear o modificar fitxers a `src/` i `test/`, i l'estat de les tasques a `TASKS.md`.
- Mai modifiquis `AGENTS.md`, `SPECIFICATIONS.md`, `.devcontainer/` ni `requirements.txt`.
- Mai executis comandes `git` (els commits els fa el desenvolupador).
- No implementis funcionalitats que no apareguin a `TASKS.md` (per exemple, més guardes o un rànquing).
- No trenquis els escenaris GS anteriors: tots els tests existents han de continuar passant. L'única excepció són els escenaris marcats **[v2.0]** que substitueixen una versió anterior (com el GS-11): en aquest cas, adapta el test a la versió nova.
- Si una especificació és ambigua, pregunta abans d'implementar.
