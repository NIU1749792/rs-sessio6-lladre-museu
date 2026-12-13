# AGENTS.md — Directives per a OpenCode

## Entorn i Stack Tècnic
- Llenguatge del servidor: Python 3.11+ amb Flask (només les llibreries de `requirements.txt`: Flask, pytest i pytest-flask).
- Llenguatge del client: JavaScript vanilla i Canvas 2D, sense llibreries de jocs (res de Phaser, p5.js, etc.) ni frameworks de frontend.
- Arquitectura: tota la lògica del joc és a Python (`src/joc.py`). El JavaScript només captura les tecles, crida l'API i dibuixa l'estat que rep (RNF-02, RNF-03).
- Sense base de dades. L'estat de la partida es guarda en memòria al servidor (una sola partida).
- [v3.0] El rànquing es guarda en un fitxer JSON (`data/ranquing.json`) amb el mòdul `json` de Python. La ruta del fitxer es llegeix de `app.config["FITXER_RANQUING"]` perquè els tests facin servir un fitxer temporal (`tmp_path`).

## Estructura del Repositori
- `src/nivell.py` → constants del joc i del nivell (apartats 1.1 i 1.2 de `SPECIFICATIONS.md`). [v4.0] Inclou el museu de 5 sales.
- `src/joc.py` → lògica del joc: lladre, obres, parets, sortida, guardes i màquina d'estats de cada guarda.
- `src/ranquing.py` → [v3.0] llegir, validar, desar i ordenar el rànquing (sense Flask).
- `src/app.py` → servidor Flask i API (`GET /`, `POST /api/reiniciar`, `POST /api/pas`, [v3.0] `GET /api/ranquing` i `POST /api/ranquing`).
- `src/templates/index.html` → pàgina amb el Canvas.
- `src/static/joc.js` → captura de tecles, bucle de 50 ms i dibuix. [v4.0] Una funció de dibuix per a cada element (per exemple `dibuixarLladre`, `dibuixarGuarda`, `dibuixarObra`, `dibuixarSortida`, `dibuixarParet`, `dibuixarTerra`).
- `data/` → [v3.0] fitxer `ranquing.json` (no es puja a git).
- `test/` → proves amb pytest (`conftest.py`, `test_joc.py`, `test_api.py`, [v3.0] `test_ranquing.py`, [v4.0] `test_nivell.py`).

## Comandes de Desenvolupament
- Executar l'aplicació: `python3 src/app.py` (servidor a `http://localhost:5000`).
- Executar tots els tests: `python3 -m pytest test`
- Executar un fitxer de tests: `python3 -m pytest test/test_joc.py`

## Convencions de Codi
- Estil: PEP8.
- Idioma del codi i comentaris: català (noms de variables, funcions i classes). No afegeixis àlies ni noms en anglès.
- Els missatges que veu el jugador han de coincidir literalment amb els de `SPECIFICATIONS.md` ("Has guanyat", "T'han atrapat", "Obres: X/3", "Temps: N s", [v3.0] "Nom no vàlid", "No es pot desar la puntuació").
- Els temps es compten en **passos enters** (1 pas = 0,05 s), no amb nombres decimals: 2 s = 40 passos, 4 s = 80 passos.
- La classe del joc s'ha de poder crear amb una configuració pròpia (posicions del lladre, del guarda, obres, parets, sortida i ruta) perquè els tests puguin preparar cada escenari. Sense configuració, fa servir el nivell de `src/nivell.py`.
- [v3.0] El joc guarda els guardes en una llista. La configuració accepta la clau `guardes` (una llista amb la posició, la ruta, l'estat i la direcció de cada guarda). Si la configuració no té la clau `guardes`, es crea un sol guarda amb les claus antigues (`posicio_guarda`, `ruta_guarda`, `estat_guarda`, `direccio_guarda`), perquè els tests GS-01..GS-21 continuïn funcionant sense canvis. Els atributs antics del joc (per exemple `posicio_guarda` i `estat_guarda`) han de continuar retornant les dades del primer guarda.
- El servidor Flask s'arrenca amb `host="0.0.0.0"` i `port=5000`, perquè funcioni dins del contenidor.

## Convencions de Test
- Cada escenari Gherkin (GS-xx) de `SPECIFICATIONS.md` ha de tenir com a mínim un test amb el seu identificador al nom (ex. `test_gs01_moviment_lladre`).
- Els tests de la lògica criden directament `src/joc.py`, sense Flask ni navegador (RNF-04).
- La interpolació del navegador (RNF-06) només afecta el dibuix: no pot canviar l'estat del joc ni la freqüència de peticions a `/api/pas`.
- [v4.0] Els tests del nivell (`test/test_nivell.py`) fan servir el nivell per defecte (`Joc()` sense configuració). L'aspecte dels personatges no es prova amb pytest: es comprova obrint el joc al navegador.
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
- [v4.0] A l'Increment 4 no modifiquis `src/joc.py`, `src/app.py` ni `src/ranquing.py`: les regles no canvien. Els dibuixos es fan amb formes del Canvas 2D (rectangles, cercles, camins), sense fitxers d'imatge ni llibreries.
- Només pots crear o modificar fitxers a `src/` i `test/`, i l'estat de les tasques a `TASKS.md`. [v3.0] L'aplicació pot escriure `data/ranquing.json` en executar-se, però tu no has de crear-lo a mà.
- Mai modifiquis `AGENTS.md`, `SPECIFICATIONS.md`, `.devcontainer/` ni `requirements.txt`.
- Mai executis comandes `git` (els commits els fa el desenvolupador).
- No implementis funcionalitats que no apareguin a `TASKS.md` (per exemple, més nivells, un estat Sospitós o més de 2 guardes).
- No trenquis els escenaris GS anteriors: tots els tests existents han de continuar passant. L'única excepció són els escenaris marcats **[v2.0]** o **[v3.0]** que substitueixen una versió anterior (com el GS-11): en aquest cas, adapta el test a la versió nova.
- Si una especificació és ambigua, pregunta abans d'implementar.
