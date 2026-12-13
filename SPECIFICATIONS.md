# SPECIFICATIONS.md — El Lladre del Museu (v4.0)

> **Historial de versions**
> - v1.0 — Increment 1 (MVP): un nivell, un guarda, victòria i derrota.
> - v2.0 — Increment 2: les parets tapen la visió del guarda i el moviment es dibuixa de manera fluida. Els canvis respecte a la v1.0 porten l'etiqueta **[v2.0]**.
> - v3.0 — Increment 3: un segon guarda i un rànquing amb els 5 millors temps. Els canvis respecte a la v2.0 porten l'etiqueta **[v3.0]**.
> - v4.0 — Increment 4: un mapa de museu amb 5 sales i portes, i personatges i objectes dibuixats amb figures reconeixibles en lloc de quadrats. Els canvis respecte a la v3.0 porten l'etiqueta **[v4.0]**.

## 1. Visió General

Un joc 2D d'infiltració que es juga al navegador, on el jugador controla un lladre amb les fletxes del teclat.

L'objectiu del joc és robar 3 obres d'un museu i escapar per la sortida, i la partida es perd si el guarda atrapa el lladre, és a dir, si el lladre és 4 s seguits dins el seu camp de visió.

A l'Increment 1 (MVP) només hi haurà un guarda i les funcions bàsiques: que els personatges es moguin, que el lladre pugui robar les obres i que el guarda pugui patrullar la seva ruta, perseguir el lladre quan el veu i tornar a la ruta quan el perd. A l'Increment 1 les parets bloquegen el moviment, però no tapen la visió del guarda.

**[v2.0]** A l'Increment 2 les parets també tapen la visió del guarda, de manera que el lladre s'hi pot amagar al darrere, i el navegador dibuixa el moviment de manera fluida, a la freqüència de refresc de la pantalla, sense canviar el ritme de 20 passos per segon del servidor.

**[v3.0]** A l'Increment 3 hi ha dos guardes, cadascun amb la seva ruta i el seu estat, i quan el jugador guanya pot desar el seu nom i el seu temps en un rànquing que mostra els 5 millors temps (els més curts). El rànquing es guarda en un fitxer JSON al servidor, de manera que es manté encara que es reiniciï Flask.

**[v4.0]** A l'Increment 4 el nivell passa a ser un museu amb 5 sales connectades per portes (13 parets en lloc de 3), i el navegador dibuixa el lladre, els guardes, les obres, la sortida, les parets i el terra amb figures fetes amb el Canvas. Les regles del joc no canvien: per a la lògica, el lladre, els guardes i les obres continuen sent quadrats de 20 × 20 px.

El joc estarà dividit en JS + Canvas, que és la part del navegador: els gràfics i la lectura del teclat. Després hi haurà la part de Flask, que és tota la lògica del joc: el moviment, les col·lisions amb les parets, el comportament del guarda, robar les obres i la victòria o la derrota. El navegador envia les tecles a Flask, i Flask li retorna l'estat del joc per dibuixar-lo.

### 1.1 Paràmetres del joc

| Paràmetre | Valor |
| --- | --- |
| Mida del mapa | 1000 × 800 px. L'origen (0, 0) és la cantonada superior esquerra; la x creix cap a la dreta i la y cap avall. |
| Passos del joc per segon | 20 (1 pas = 0,05 s) |
| Mida del lladre, del guarda i de les obres | Quadrats de 20 × 20 px. La seva posició és el **centre** del quadrat. **[v4.0]** Aquesta és la caixa de col·lisió; el dibuix pot ocupar fins a 28 × 28 px al voltant del centre, però no canvia la caixa. |
| Velocitat del lladre | 4 px per pas (80 px/s) |
| Velocitat del guarda | 2 px per pas (40 px/s) |
| Nombre d'obres | 3 |
| Nombre de guardes | **[v3.0]** 2. A la v1.0 i la v2.0 n'hi havia 1. Cada guarda té la seva ruta, la seva posició, la seva direcció i el seu estat. Els guardes no xoquen entre ells. |
| Radi del con de visió | 100 px, mesurats entre el centre del guarda i el centre del lladre |
| Línia de visió **[v2.0]** | El segment que va del centre del guarda al centre del lladre. Una paret tapa la visió si aquest segment toca o travessa el seu rectangle. |
| Freqüència de dibuix **[v2.0]** | La de la pantalla (`requestAnimationFrame`, normalment 60 fps) |
| Angle del con de visió | 90° en total (45° a cada costat de la direcció on mira el guarda) |
| Direcció on mira el guarda | La direcció de l'últim moviment del guarda |
| Les parets tapen la visió? | **[v2.0]** Sí. A la v1.0 no la tapaven. |
| Temps dins el con per ser atrapat | 4 s seguits = 80 passos (es reinicia quan el lladre surt del con) |
| Temps per perdre el lladre | 2 s seguits sense veure'l = 40 passos (cada guarda té el seu comptador) |
| Temps dins el con **[v3.0]** | Un sol comptador per a la partida: suma 1 pas si **algun** guarda veu el lladre i torna a 0 quan **cap** guarda el veu. |
| Aspecte **[v4.0]** | Lladre: figura fosca amb antifaç i un sac. Guarda: figura amb uniforme blau i gorra, girada cap a la seva direcció, i lot (llanterna) al davant. Obra no robada: quadre amb marc daurat. Sortida: porta verda amb el text "SORTIDA". Parets: color pedra amb vora fosca. Terra: rajoles. Tot es dibuixa amb formes del Canvas 2D, sense imatges externes. |
| Rànquing **[v3.0]** | Els 5 millors temps (en segons enters, de menor a major). Nom de 1 a 12 caràcters. Es desa a `data/ranquing.json`. |

### 1.2 Nivell

**[v4.0]** El nivell és el museu de 5 sales de l'apartat 3.4. Els valors de la v3.0 que canvien es marquen **[v4.0]**.

Hi ha un sol nivell fix. Les parets i la sortida són rectangles definits per `(x, y, amplada, alçada)`, on `(x, y)` és la cantonada superior esquerra.

| Element | Valor |
| --- | --- |
| Posició inicial del lladre | (60, 740) |
| Sortida | Rectangle (20, 20, 60, 60) |
| Obres **[v4.0]** | (500, 400), (900, 150) i (850, 650) |
| Parets **[v4.0]** (13) | Envans entre sales: (330, 0, 20, 300), (330, 380, 20, 180), (330, 640, 20, 160), (0, 420, 140, 20), (220, 420, 110, 20), (650, 0, 20, 100), (650, 180, 20, 240), (650, 500, 20, 300), (670, 300, 150, 20) i (900, 300, 100, 20). Vitrines i pedestals: (470, 200, 60, 20), (760, 560, 20, 120) i (150, 600, 60, 20). |
| Ruta del guarda 1 **[v4.0]** (tancada, galeria central) | (400, 100) → (600, 100) → (600, 700) → (400, 700) → (400, 100) |
| Posició inicial del guarda 1 **[v4.0]** | (400, 100), en estat Patrullant, mirant cap a (600, 100) |
| Ruta del guarda 2 **[v3.0] [v4.0]** (tancada, sala de pintura) | (720, 60) → (960, 60) → (960, 240) → (720, 240) → (720, 60) |
| Posició inicial del guarda 2 **[v4.0]** | (720, 60), en estat Patrullant, mirant cap a (960, 60) |

Definicions que fan servir els requisits:
- **Tocar**: dos quadrats o rectangles es toquen quan les seves àrees se solapen.
- **Arribar a la sortida**: el quadrat del lladre toca el rectangle de la sortida.
- **Arribar a un punt de la ruta**: el centre del guarda és a 2 px o menys del punt.

### 1.3 Arquitectura i API

- El navegador fa una petició `POST /api/pas` cada 50 ms amb les fletxes premudes en aquell moment, per exemple `{"tecles": ["ArrowRight"]}`. Si hi ha una fletxa horitzontal i una de vertical alhora, el lladre es mou en totes dues direccions.
- **[v2.0]** Per cada petició, Flask executa els passos de joc que toquen segons el **temps real** transcorregut des de l'inici de la partida: com a mínim 1 i com a màxim 10 per petició. Així el joc va a 20 passos per segon encara que les peticions arribin amb retard (a la v1.0 s'executava sempre 1 pas per petició). Després retorna l'estat complet del joc en JSON: el lladre, **[v3.0]** la llista `guardes` (posició, direcció i estat de cada guarda; es manté també la clau `guarda` amb el primer guarda), les obres, les parets, la sortida, el marcador i el resultat (`en_curs`, `victoria` o `derrota`).
- `POST /api/reiniciar` crea una partida nova. El navegador el crida en carregar la pàgina.
- `GET /` retorna la pàgina del joc amb el Canvas de 1000 × 800 px.
- Quan la partida ha acabat, `POST /api/pas` retorna l'estat sense canviar-lo.
- **[v3.0]** `GET /api/ranquing` retorna els 5 millors temps, de menor a major, com a llista JSON de `{"nom": ..., "temps": ...}` (temps en segons). Si el fitxer no existeix, retorna `[]`.
- **[v3.0]** `POST /api/ranquing` amb `{"nom": "Anna"}` desa el nom i el temps de la partida actual i retorna el top 5 amb codi 201. Només es pot fer si la partida acaba amb victòria i una sola vegada per partida; si no, retorna 409 amb `{"error": "No es pot desar la puntuació"}`. El nom s'escriu sense espais a l'inici ni al final i ha de tenir entre 1 i 12 caràcters; si no, retorna 400 amb `{"error": "Nom no vàlid"}`. Si hi ha temps iguals, queda primer el que es va desar abans.
- **[v3.0]** El fitxer del rànquing és `data/ranquing.json` (UTF-8). Si no existeix, es crea en desar la primera puntuació. La ruta es pot canviar amb la configuració de Flask perquè els tests facin servir un fitxer temporal.

Ordre de cada pas de joc:
1. Moure el lladre segons les tecles (RF-01, RF-02).
2. Comprovar si toca una obra (RF-03) i si ha arribat a la sortida (RF-04, RF-05). Si guanya, el pas acaba aquí.
3. Calcular si **cada** guarda veu el lladre (RF-07), amb la posició nova del lladre i la posició i direcció actuals de cada guarda.
4. Actualitzar els comptadors i fer les transicions d'estat de cada guarda (RF-09, RF-10, RF-11). **[v3.0]** Sumar 1 pas a `temps_dins_con` si algun guarda veu el lladre, o posar-lo a 0 si cap el veu (RF-12, RF-13 [v3.0]).
5. Comprovar la derrota (RF-12). Si perd, el pas acaba aquí.
6. Moure cada guarda segons el seu estat nou (RF-06, RF-09, RF-10). El guarda tampoc pot travessar parets: si el moviment el fa entrar en una paret, prova de moure's només en l'eix x i després només en l'eix y.
7. Sumar 1 pas al temps de partida (RF-14).

## 2. User Stories (Històries d'Usuari)

Patró: **Com a** [rol], **vull** [acció], **per a** [benefici].

- **US-01:** Com a jugador, vull moure el lladre en les 4 direccions (esquerra, dreta, amunt i avall) amb les fletxes del teclat per a desplaçar-me per la sala.
- **US-02:** Com a jugador, vull robar una obra quan el lladre hi passa per sobre per a anar completant l'objectiu del joc.
- **US-03:** Com a jugador, vull guanyar la partida quan el lladre arriba a la sortida amb les 3 obres per a completar el nivell.
- **US-04:** Com a jugador, vull que el guarda patrulli una ruta determinada per a haver de planificar per on passa el lladre.
- **US-05:** Com a jugador, vull que el guarda tingui un camp de visió per a saber quines zones he d'evitar.
- **US-06:** Com a jugador, vull que el guarda persegueixi el lladre quan el veu per a tenir un repte en el joc.
- **US-07:** Com a jugador, vull que el guarda perdi el lladre si deixa de veure'l durant 2 s i torni a la seva ruta per a poder escapar si m'allunyo a temps.
- **US-08:** Com a jugador, vull perdre la partida si el lladre és 4 s seguits dins el camp de visió del guarda per a sentir el risc de ser descobert.
- **US-09:** Com a jugador, vull veure un marcador amb les obres robades i el temps per a saber com va la partida.
- **US-10 [v2.0]:** Com a jugador, vull que les parets tapin la visió del guarda per a poder amagar-me darrere seu.
- **US-11 [v2.0]:** Com a jugador, vull que el lladre i el guarda es moguin de manera fluida per a controlar millor el lladre.
- **US-12 [v3.0]:** Com a jugador, vull que hi hagi dos guardes amb rutes diferents per a tenir un repte més difícil.
- **US-13 [v3.0]:** Com a jugador, vull escriure el meu nom quan guanyo per a desar el meu temps al rànquing.
- **US-14 [v3.0]:** Com a jugador, vull veure els 5 millors temps per a saber si he millorat i competir amb altres jugadors.
- **US-15 [v4.0]:** Com a jugador, vull que el lladre, els guardes i les obres tinguin un aspecte reconeixible per a entendre d'un cop d'ull què és cada cosa.
- **US-16 [v4.0]:** Com a jugador, vull un museu amb diverses sales i portes per a tenir més llocs on amagar-me i haver de planificar la ruta.

## 3. Models (Mermaid)

### 3.1 Diagrama d'estats del guarda

El guarda té tres estats: **Patrullant**, **Perseguint** i **Tornant**. **[v3.0]** Cada guarda té la seva pròpia màquina d'estats, amb el seu `temps_sense_veure`; el `temps_dins_con` és compartit per tota la partida. La partida acaba en derrota quan el guarda atrapa el lladre. Cada transició segueix el format `esdeveniment [condició] / acció`.

```mermaid
stateDiagram-v2
    [*] --> Patrullant
    Patrullant : Patrullant
    Patrullant : do / avançar 2 px per pas cap al següent punt de la ruta
    Perseguint : Perseguint
    Perseguint : entry / temps_sense_veure = 0
    Perseguint : do / avançar 2 px per pas cap a l'última posició coneguda del lladre
    Perseguint : do / actualitzar temps_dins_con i temps_sense_veure
    Tornant : Tornant a la ruta
    Tornant : do / avançar 2 px per pas cap al punt de la ruta més proper

    Patrullant --> Perseguint : pas_de_joc [lladre dins el con] / guardar posició del lladre
    Perseguint --> Tornant : pas_de_joc [temps_sense_veure >= 2 s] / buscar el punt de la ruta més proper
    Tornant --> Perseguint : pas_de_joc [lladre dins el con] / guardar posició del lladre
    Tornant --> Patrullant : pas_de_joc [ha arribat a la ruta] / reprendre la ruta
    Perseguint --> [*] : pas_de_joc [temps_dins_con >= 4 s] / atrapar el lladre
```

- **pas_de_joc** és l'esdeveniment que Flask genera 20 vegades per segon (cada 0,05 s). A cada pas es comproven les condicions de les transicions.
- **lladre dins el con** vol dir que la distància entre el guarda i el lladre és de 100 px o menys, que el lladre és a 45° o menys de la direcció on mira el guarda (90° en total) i **[v2.0]** que cap paret talla la línia de visió entre tots dos.
- **temps_dins_con** suma 0,05 s a cada pas en què el guarda veu el lladre, i torna a 0 quan el lladre surt del con. Per això els 4 s han de ser seguits. **[v3.0]** Amb dos guardes, suma si algun guarda veu el lladre i torna a 0 només quan cap guarda el veu.
- **temps_sense_veure** suma 0,05 s a cada pas en què el guarda no veu el lladre, i torna a 0 quan el torna a veure.
- Mentre és a Perseguint i veu el lladre, el guarda actualitza a cada pas l'última posició coneguda del lladre.
- En arribar a la ruta (Tornant → Patrullant), el guarda continua cap al punt següent d'aquell punt de la ruta.
- L'estat final només representa la derrota. Si el jugador guanya, la partida s'atura i el guarda deixa de moure's en l'estat on sigui.

### 3.2 Diagrama de flux: un pas de joc

```mermaid
flowchart TD
    A(( )) --> B(Rebre les tecles del navegador)
    B --> C(Moure el lladre si no hi ha cap paret ni vora del mapa)
    C --> D{Toca una obra no robada?}
    D -- Sí --> E(Marcar l'obra com a robada)
    D -- No --> F{És a la sortida amb 3 obres?}
    E --> F
    F -- Sí --> G(Mostrar Has guanyat)
    F -- No --> H(Actualitzar cada guarda segons el seu estat)
    H --> I{Algun guarda veu el lladre?}
    I -- Sí --> J(Sumar 0,05 s a temps_dins_con)
    I -- No --> K(Posar temps_dins_con a 0)
    J --> L{temps_dins_con >= 4 s?}
    L -- Sí --> M(Mostrar T'han atrapat)
    L -- No --> N(Enviar l'estat del joc al navegador)
    K --> N
    N --> B
    G --> Z((( )))
    M --> Z
```

**[v3.0]** Els nodes H i I ara parlen de **cada** guarda i d'**algun** guarda (a la v2.0 només n'hi havia un).

### 3.3 Diagrama de seqüència: desar una puntuació al rànquing [v3.0]

```mermaid
sequenceDiagram
    actor J as Jugador
    participant N as Navegador (joc.js)
    participant F as Flask (app.py)
    participant R as ranquing.json
    J->>N: Arriba a la sortida amb les 3 obres
    N->>F: POST /api/pas
    F-->>N: resultat = victoria, temps
    N->>J: Mostra "Has guanyat" i el camp del nom
    J->>N: Escriu el nom i prem Desar
    N->>F: POST /api/ranquing {"nom": "Anna"}
    alt Nom vàlid i partida guanyada no desada
        F->>R: Afegir {nom, temps} i desar
        F-->>N: 201 + top 5
        N->>J: Mostra el rànquing
    else Nom buit o massa llarg
        F-->>N: 400 "Nom no vàlid"
        N->>J: Mostra "Nom no vàlid"
    else Partida no guanyada o ja desada
        F-->>N: 409 "No es pot desar la puntuació"
    end
```

### 3.4 Mapa de sales del museu [v4.0]

Cada node és una sala i cada línia és una porta de 80 px d'amplada entre dues sales (coordenades del forat de la paret).

```mermaid
flowchart LR
    A["Sala d'entrada<br/>inici del lladre"] -- "porta (140-220, y 420)" --- B["Vestíbul<br/>sortida"]
    A -- "porta (x 330, 560-640)" --- C["Galeria central<br/>obra (500, 400) i guarda 1"]
    B -- "porta (x 330, 300-380)" --- C
    C -- "porta (x 650, 100-180)" --- D["Sala de pintura<br/>obra (900, 150) i guarda 2"]
    C -- "porta (x 650, 420-500)" --- E["Sala d'escultura<br/>obra (850, 650)"]
    E -- "porta (820-900, y 300)" --- D
```

## 4. Requisits

Patró sintàctic SOPHIST: *[Si / Tan aviat com + condició] El sistema ha de / hauria de / podrà + procés + objecte + [detalls]*.

### 4.1 Requisits funcionals (RF)

| ID | Requisit | US |
| --- | --- | --- |
| RF-01 | Tan aviat com el jugador premi una fletxa del teclat, el sistema ha de moure el lladre 4 px per pas de joc en la direcció de la fletxa. | US-01 |
| RF-02 | Si el moviment del lladre el fa entrar en una paret o sortir del mapa de 1000 × 800 px, el sistema ha de mantenir el lladre a la posició on era. | US-01 |
| RF-03 | Tan aviat com el lladre toqui una obra que no ha estat robada, el sistema ha de marcar l'obra com a robada i treure-la del mapa. | US-02 |
| RF-04 | Si el lladre arriba a la sortida amb les 3 obres robades, el sistema ha d'acabar la partida amb victòria i mostrar el missatge "Has guanyat". | US-03 |
| RF-05 | Si el lladre arriba a la sortida amb menys de 3 obres robades, el sistema ha de continuar la partida sense cap canvi. | US-03 |
| RF-06 | Si el guarda és en estat Patrullant, el sistema ha de moure el guarda 2 px per pas de joc cap al següent punt de la seva ruta, que és tancada i es repeteix. | US-04 |
| RF-07 [v2.0] | El sistema ha de considerar que el guarda veu el lladre si la distància entre tots dos és de 100 px o menys, el lladre és a 45° o menys de la direcció on mira el guarda i cap paret toca ni travessa el segment que va del centre del guarda al centre del lladre. | US-05, US-10 |
| RF-08 | El sistema ha de dibuixar al mapa el camp de visió del guarda. | US-05 |
| RF-09 | Tan aviat com el guarda vegi el lladre en estat Patrullant o Tornant, el sistema ha de canviar el guarda a l'estat Perseguint i moure'l 2 px per pas de joc cap a la posició del lladre. | US-06 |
| RF-10 | Si el guarda en estat Perseguint porta 2 s seguits sense veure el lladre, el sistema ha de canviar el guarda a l'estat Tornant i moure'l cap al punt de la seva ruta més proper. | US-07 |
| RF-11 | Tan aviat com el guarda en estat Tornant arribi a la seva ruta, el sistema ha de canviar el guarda a l'estat Patrullant. | US-07 |
| RF-12 [v3.0] | Si el lladre és 4 s seguits dins el camp de visió d'algun guarda, el sistema ha d'acabar la partida amb derrota i mostrar el missatge "T'han atrapat". | US-08, US-12 |
| RF-13 [v3.0] | Tan aviat com el lladre no sigui dins el camp de visió de cap guarda, el sistema ha de reiniciar a 0 el temps que el lladre porta dins el camp de visió. | US-08, US-12 |
| RF-14 | El sistema ha de proveir al jugador la capacitat de veure un marcador amb el nombre d'obres robades (de 0 a 3) i el temps de partida en segons. **[v4.0]** El marcador es mostra al panell lateral, al costat del rànquing, perquè no tapi el mapa. | US-09 |
| RF-15 [v3.0] | El sistema ha de moure cada guarda per la seva pròpia ruta i aplicar a cada guarda, per separat, les regles RF-06 a RF-11. | US-12 |
| RF-16 [v3.0] | Tan aviat com la partida acabi amb victòria, el sistema ha de proveir al jugador la capacitat d'escriure un nom i desar-lo al rànquing amb el temps de la partida en segons. | US-13 |
| RF-17 [v3.0] | Si el nom, sense espais a l'inici ni al final, té 0 caràcters o més de 12, el sistema ha de rebutjar-lo i mostrar el missatge "Nom no vàlid". | US-13 |
| RF-18 [v3.0] | Si la partida no ha acabat amb victòria o la puntuació ja s'ha desat, el sistema ha de rebutjar la petició de desar amb el missatge "No es pot desar la puntuació". | US-13 |
| RF-19 [v3.0] | El sistema ha de proveir al jugador la capacitat de veure els 5 millors temps del rànquing, ordenats de menor a major, amb el nom i el temps en segons. | US-14 |
| RF-20 [v4.0] | El sistema ha de dibuixar el lladre, cada guarda, les obres no robades, la sortida, les parets i el terra amb l'aspecte de l'apartat 1.1, i cada guarda girat cap a la seva direcció. | US-15 |
| RF-21 [v4.0] | El sistema ha de carregar per defecte el nivell del museu de l'apartat 1.2, amb 5 sales connectades per portes de 80 px, en què totes les obres i la sortida són accessibles des de la posició inicial del lladre. | US-16 |

### 4.2 Requisits no funcionals (RNF)

| ID | Requisit | Tipus |
| --- | --- | --- |
| RNF-01 [v2.0] | El sistema ha de calcular 20 passos de joc per segon de temps real, encara que les peticions del navegador arribin amb retard. | Rendiment |
| RNF-02 | El sistema ha d'executar tota la lògica del joc (moviment, col·lisions, guarda, victòria i derrota) al servidor Flask, en Python. | Arquitectura |
| RNF-03 | El navegador només ha d'enviar a Flask les tecles premudes i dibuixar al Canvas l'estat del joc que rep. | Arquitectura |
| RNF-04 | El sistema ha de permetre provar la lògica del joc amb pytest sense obrir el navegador. | Provabilitat |
| RNF-05 | El sistema ha de funcionar en la versió actual de Chrome i de Firefox sense instal·lar cap complement. | Portabilitat |
| RNF-06 [v2.0] | El navegador ha de dibuixar el joc amb `requestAnimationFrame` i interpolar linealment les posicions del lladre i del guarda entre els dos últims estats rebuts de `/api/pas`. El JavaScript no ha de calcular cap regla del joc. | Usabilitat (US-11) |
| RNF-07 [v3.0] | El sistema ha de guardar el rànquing al fitxer `data/ranquing.json`, de manera que es mantingui encara que es reiniciï el servidor Flask. | Persistència |
| RNF-08 [v4.0] | El dibuix nou no ha de canviar la caixa de col·lisió de 20 × 20 px ni cap regla del joc: només canvien `src/nivell.py` (dades del nivell), `src/static/joc.js` i `src/templates/index.html`. No es fan servir imatges externes ni llibreries de dibuix. | Mantenibilitat |

## 5. Criteris d'acceptació i proves (Gherkin scenarios)

Cada escenari (GS) és un criteri d'acceptació amb valors concrets i es converteix en un test de pytest. Un pas de joc dura 0,05 s, de manera que 2 s són 40 passos i 4 s són 80 passos. Els escenaris fan servir posicions pròpies (no les del nivell de l'apartat 1.2); els elements que no s'esmenten no hi són.

```gherkin
# Moviment del lladre (US-01)
Escenari: GS-01 El lladre es mou amb una fletxa (RF-01)
  Donat que el lladre és a (100, 100) i no té cap paret a la dreta
  Quan el jugador prem la fletxa dreta durant 1 pas de joc
  Llavors el lladre és a (104, 100)

Escenari: GS-02 Una paret bloqueja el lladre (RF-02)
  Donat que el lladre és a (100, 100)
  I hi ha una paret (110, 80, 20, 40) just a la seva dreta
  Quan el jugador prem la fletxa dreta durant 1 pas de joc
  Llavors el lladre continua a (100, 100)

Escenari: GS-03 El lladre no surt del mapa (RF-02)
  Donat que el lladre és a (990, 400), tocant la vora dreta del mapa
  Quan el jugador prem la fletxa dreta durant 1 pas de joc
  Llavors el lladre continua a (990, 400)

# Obres i victòria (US-02, US-03)
Escenari: GS-04 Robar una obra (RF-03)
  Donat que el lladre té 0 obres robades i hi ha una obra a (300, 200)
  Quan el lladre arriba a (300, 200)
  Llavors l'obra desapareix del mapa
  I el lladre té 1 obra robada

Escenari: GS-05 Guanyar amb les 3 obres (RF-04)
  Donat que el lladre té 3 obres robades
  Quan el lladre arriba a la sortida
  Llavors la partida acaba amb victòria
  I es mostra el missatge "Has guanyat"

Escenari: GS-06 Arribar a la sortida sense totes les obres (RF-05)
  Donat que el lladre té 2 obres robades
  Quan el lladre arriba a la sortida
  Llavors la partida continua
  I el lladre continua tenint 2 obres robades

# Guarda (US-04 a US-07)
Escenari: GS-07 El guarda patrulla la seva ruta (RF-06)
  Donat que el guarda és en estat Patrullant a (500, 100)
  I el següent punt de la seva ruta és (600, 100)
  I el lladre és fora del seu camp de visió
  Quan passa 1 pas de joc
  Llavors el guarda és a (502, 100)

Escenari: GS-08 El guarda veu el lladre (RF-07)
  Donat que el guarda és a (500, 400) mirant cap a la dreta
  Quan el lladre és a (580, 400), a 80 px i 0° de la seva direcció
  Llavors el guarda veu el lladre

Escenari: GS-09 El lladre és massa lluny (RF-07)
  Donat que el guarda és a (500, 400) mirant cap a la dreta
  Quan el lladre és a (620, 400), a 120 px
  Llavors el guarda no veu el lladre

Escenari: GS-10 El lladre és fora de l'angle de visió (RF-07)
  Donat que el guarda és a (500, 400) mirant cap a la dreta
  Quan el lladre és a (500, 480), a 80 px però a 90° de la seva direcció
  Llavors el guarda no veu el lladre

# [v2.0] Substitueix el GS-11 de la v1.0 ("les parets no tapen la visió")
Escenari: GS-11 Una paret tapa la visió (RF-07 [v2.0])
  Donat que el guarda és a (500, 400) mirant cap a la dreta
  I hi ha una paret (530, 380, 10, 40) entre el guarda i el punt (580, 400)
  Quan el lladre és a (580, 400)
  Llavors el guarda no veu el lladre

Escenari: GS-20 Una paret que no talla la línia de visió no tapa res (RF-07 [v2.0])
  Donat que el guarda és a (500, 400) mirant cap a la dreta
  I hi ha una paret (530, 340, 10, 40), per sobre de la línia entre el guarda i el punt (580, 400)
  Quan el lladre és a (580, 400)
  Llavors el guarda veu el lladre

Escenari: GS-21 El lladre amagat darrere una paret no és perseguit (RF-07 [v2.0], RF-09)
  Donat que el guarda és en estat Patrullant a (500, 400) mirant cap a la dreta
  I hi ha una paret (530, 380, 10, 40) entre el guarda i el lladre
  Quan el lladre és a (580, 400) durant 1 pas de joc
  Llavors el guarda continua en estat Patrullant
  I el temps dins el camp de visió és 0

Escenari: GS-12 El guarda comença a perseguir (RF-09)
  Donat que el guarda és en estat Patrullant a (500, 400) mirant cap a la dreta
  Quan el lladre entra al seu camp de visió a (580, 400)
  Llavors el guarda passa a l'estat Perseguint
  I en el mateix pas el guarda es mou fins a (502, 400)

Escenari: GS-13 El guarda perd el lladre després de 2 s (RF-10)
  Donat que el guarda és en estat Perseguint
  Quan el lladre és fora del seu camp de visió durant 40 passos seguits
  Llavors el guarda passa a l'estat Tornant

Escenari: GS-14 El guarda encara no perd el lladre (RF-10)
  Donat que el guarda és en estat Perseguint
  Quan el lladre és fora del seu camp de visió durant 30 passos seguits
  Llavors el guarda continua en estat Perseguint

Escenari: GS-15 El guarda torna a patrullar (RF-11)
  Donat que el guarda és en estat Tornant
  Quan el guarda arriba a un punt de la seva ruta
  Llavors el guarda passa a l'estat Patrullant

Escenari: GS-16 El guarda torna a veure el lladre mentre torna (RF-09)
  Donat que el guarda és en estat Tornant
  Quan el lladre entra al seu camp de visió
  Llavors el guarda passa a l'estat Perseguint

# Derrota i marcador (US-08, US-09)
Escenari: GS-17 El guarda atrapa el lladre (RF-12)
  Donat que la partida està en curs
  Quan el lladre és dins el camp de visió del guarda durant 80 passos seguits
  Llavors la partida acaba amb derrota
  I es mostra el missatge "T'han atrapat"

Escenari: GS-18 El temps dins el camp de visió es reinicia (RF-13)
  Donat que el lladre ha estat dins el camp de visió del guarda durant 60 passos seguits
  Quan el lladre surt del camp de visió durant 1 pas
  I després torna a entrar-hi durant 40 passos
  Llavors la partida continua
  I el temps dins el camp de visió és de 2 s

Escenari: GS-19 El marcador mostra l'estat de la partida (RF-14)
  Donat que el lladre ha robat 1 obra
  Quan han passat 30 s (600 passos) des de l'inici de la partida
  Llavors el marcador mostra "Obres: 1/3" i "Temps: 30 s"

# [v3.0] Dos guardes (US-12)
Escenari: GS-22 Els dos guardes es mouen cadascun per la seva ruta (RF-15)
  Donat que el guarda A és en estat Patrullant a (500, 100) i el següent punt de la seva ruta és (600, 100)
  I el guarda B és en estat Patrullant a (200, 500) i el següent punt de la seva ruta és (200, 600)
  I el lladre és fora del camp de visió dels dos guardes
  Quan passa 1 pas de joc
  Llavors el guarda A és a (502, 100)
  I el guarda B és a (200, 502)

Escenari: GS-23 Només el guarda que veu el lladre el persegueix (RF-15)
  Donat que el guarda A és en estat Patrullant a (500, 400) mirant cap a la dreta
  I el guarda B és en estat Patrullant a (200, 700) mirant cap a la dreta
  Quan el lladre és a (580, 400) durant 1 pas de joc
  Llavors el guarda A passa a l'estat Perseguint
  I el guarda B continua en estat Patrullant

Escenari: GS-24 El temps dins el con és compartit entre els guardes (RF-12 [v3.0], RF-13 [v3.0])
  Donat que el lladre ha estat dins el camp de visió del guarda A durant 50 passos seguits
  Quan el lladre passa directament al camp de visió del guarda B, sense quedar fora de tots dos, i hi és 30 passos
  Llavors la partida acaba amb derrota
  I es mostra el missatge "T'han atrapat"

# [v3.0] Rànquing (US-13, US-14)
Escenari: GS-25 Desar el nom després de guanyar (RF-16)
  Donat que la partida ha acabat amb victòria amb un temps de 42 s
  I el rànquing és buit
  Quan el jugador desa el nom "Anna"
  Llavors el rànquing conté Anna amb 42 s
  I la resposta té el codi 201

Escenari: GS-26 Un nom buit es rebutja (RF-17)
  Donat que la partida ha acabat amb victòria
  Quan el jugador desa el nom "   "
  Llavors la resposta té el codi 400 i el missatge "Nom no vàlid"
  I el rànquing no canvia

Escenari: GS-27 No es pot desar sense haver guanyat (RF-18)
  Donat que la partida està en curs
  Quan el jugador desa el nom "Anna"
  Llavors la resposta té el codi 409 i el missatge "No es pot desar la puntuació"
  I el rànquing no canvia

Escenari: GS-28 El rànquing mostra els 5 millors temps ordenats (RF-19)
  Donat que el rànquing té els temps 50, 30, 45, 60, 35 i 40 s
  Quan el jugador consulta el rànquing
  Llavors veu els temps 30, 35, 40, 45 i 50 s, en aquest ordre

Escenari: GS-29 El rànquing buit (RF-19, RNF-07)
  Donat que el fitxer del rànquing no existeix
  Quan el jugador consulta el rànquing
  Llavors rep una llista buida

# [v4.0] Mapa del museu (US-16)
Escenari: GS-30 Cap element del nivell és dins una paret (RF-21)
  Donat el nivell per defecte de l'apartat 1.2
  Quan es comprova la posició inicial del lladre, les 3 obres i tots els punts de les rutes dels guardes
  Llavors cap d'aquests quadrats de 20 × 20 px toca cap paret ni surt del mapa

Escenari: GS-31 Totes les obres i la sortida són accessibles (RF-21)
  Donat el nivell per defecte de l'apartat 1.2
  Quan es recorren totes les posicions on pot anar el lladre des de (60, 740) amb passos de 4 px
  Llavors el lladre pot tocar les 3 obres
  I el lladre pot arribar a la sortida

Escenari: GS-32 Cada guarda pot fer la seva ruta sencera (RF-06, RF-21)
  Donat el nivell per defecte de l'apartat 1.2
  I el lladre és fora del camp de visió de tots els guardes
  Quan passen 1000 passos de joc
  Llavors cada guarda ha arribat als 4 punts de la seva ruta
  I cap guarda ha canviat d'estat
```

Els requisits no funcionals es comproven d'aquesta manera: RNF-01 i RNF-04 amb tests de pytest que criden directament la lògica del joc, RNF-07 **[v3.0]** amb tests de pytest-flask que fan servir un fitxer de rànquing temporal, RNF-08 **[v4.0]** comprovant que tots els tests GS-01..GS-29 continuen passant sense canviar `src/joc.py`, i RNF-02, RNF-03, RNF-05 i RNF-06 revisant el codi i provant el joc als dos navegadors.
