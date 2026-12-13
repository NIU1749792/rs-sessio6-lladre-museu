const canvas = document.getElementById("joc");
const ctx = canvas.getContext("2d");
const zonaDesar = document.getElementById("zona-desar");
const formulariRanquing = document.getElementById("formulari-ranquing");
const campNom = document.getElementById("nom");
const botoDesar = document.getElementById("boto-desar");
const missatgeRanquing = document.getElementById("missatge-ranquing");
const cosRanquing = document.getElementById("cos-ranquing");
const teclesPremudes = new Set();
const teclesFletxa = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"];
let estat = null;
let estatAnterior = null;
let momentEstatAnterior = 0;
let momentEstat = 0;
let puntuacioDesada = false;

window.addEventListener("keydown", (event) => {
  if (teclesFletxa.includes(event.key)) {
    event.preventDefault();
    teclesPremudes.add(event.key);
  }
});

window.addEventListener("keyup", (event) => {
  if (teclesFletxa.includes(event.key)) {
    event.preventDefault();
    teclesPremudes.delete(event.key);
  }
});

async function reiniciar() {
  const resposta = await fetch("/api/reiniciar", { method: "POST" });
  estat = await resposta.json();
  estatAnterior = null;
  momentEstatAnterior = 0;
  momentEstat = performance.now();
  reiniciarFormulariRanquing();
  actualitzarInterficie();
}

async function pas() {
  const resposta = await fetch("/api/pas", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ tecles: Array.from(teclesPremudes) }),
  });
  const nouEstat = await resposta.json();
  estatAnterior = estat;
  momentEstatAnterior = momentEstat;
  estat = nouEstat;
  momentEstat = performance.now();
  actualitzarInterficie();
}

function reiniciarFormulariRanquing() {
  puntuacioDesada = false;
  campNom.value = "";
  missatgeRanquing.textContent = "";
  zonaDesar.hidden = true;
}

function actualitzarInterficie() {
  if (!estat) {
    return;
  }
  zonaDesar.hidden = estat.resultat !== "victoria" || puntuacioDesada;
  if (estat.resultat !== "victoria") {
    missatgeRanquing.textContent = "";
  }
}

function mostrarRanquing(ranquing) {
  cosRanquing.textContent = "";
  for (const entrada of ranquing) {
    const fila = document.createElement("tr");
    const nom = document.createElement("td");
    nom.textContent = entrada.nom;
    const temps = document.createElement("td");
    temps.textContent = `${entrada.temps} s`;
    fila.appendChild(nom);
    fila.appendChild(temps);
    cosRanquing.appendChild(fila);
  }
}

async function carregarRanquing() {
  try {
    const resposta = await fetch("/api/ranquing");
    if (!resposta.ok) {
      return;
    }
    mostrarRanquing(await resposta.json());
  } catch (error) {
    return;
  }
}

async function desarPuntuacio(event) {
  event.preventDefault();
  if (!estat || estat.resultat !== "victoria" || puntuacioDesada) {
    return;
  }
  missatgeRanquing.textContent = "";
  botoDesar.disabled = true;
  try {
    const resposta = await fetch("/api/ranquing", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ nom: campNom.value }),
    });
    const dades = await resposta.json();
    if (resposta.status === 201) {
      puntuacioDesada = true;
      zonaDesar.hidden = true;
      mostrarRanquing(dades);
    } else {
      missatgeRanquing.textContent = dades.error || "";
    }
  } catch (error) {
    missatgeRanquing.textContent = "No es pot desar la puntuació";
  } finally {
    botoDesar.disabled = false;
  }
}

formulariRanquing.addEventListener("submit", desarPuntuacio);

async function bucle() {
  const inici = Date.now();
  try {
    await pas();
  } finally {
    const espera = Math.max(0, 50 - (Date.now() - inici));
    setTimeout(bucle, espera);
  }
}

function factorInterpolacio() {
  if (!estat || !estatAnterior) {
    return 1;
  }
  const durada = momentEstat - momentEstatAnterior;
  if (durada <= 0) {
    return 1;
  }
  const factor = (performance.now() - momentEstat) / durada;
  return Math.min(1, Math.max(0, factor));
}

function interpolar(posicioAnterior, posicioActual, factor) {
  return {
    x: posicioAnterior.x + (posicioActual.x - posicioAnterior.x) * factor,
    y: posicioAnterior.y + (posicioActual.y - posicioAnterior.y) * factor,
  };
}

function guardesDe(nouEstat) {
  if (!nouEstat) {
    return [];
  }
  if (Array.isArray(nouEstat.guardes)) {
    return nouEstat.guardes;
  }
  return nouEstat.guarda ? [nouEstat.guarda] : [];
}

function posicionsInterpolades() {
  const factor = factorInterpolacio();
  const lladre = estatAnterior
    ? interpolar(estatAnterior.lladre, estat.lladre, factor)
    : { x: estat.lladre.x, y: estat.lladre.y };
  const guardesActuals = guardesDe(estat);
  const guardesAnteriors = guardesDe(estatAnterior);
  const guardes = guardesActuals.map((guardaActual, index) => {
    const posicio = guardesAnteriors[index]
      ? interpolar(guardesAnteriors[index], guardaActual, factor)
      : { x: guardaActual.x, y: guardaActual.y };
    return {
      x: posicio.x,
      y: posicio.y,
      direccio: guardaActual.direccio || [1, 0],
      estat: guardaActual.estat,
    };
  });
  return { lladre, guardes };
}

function dibuixarRectangleCentre(x, y, mida, color) {
  ctx.fillStyle = color;
  ctx.fillRect(x - mida / 2, y - mida / 2, mida, mida);
}

function dibuixarConVisio(guarda) {
  const direccio = guarda.direccio || [1, 0];
  const angle = Math.atan2(direccio[1], direccio[0]);
  const meitat = Math.PI / 4;
  ctx.beginPath();
  ctx.moveTo(guarda.x, guarda.y);
  ctx.arc(guarda.x, guarda.y, 100, angle - meitat, angle + meitat);
  ctx.closePath();
  ctx.fillStyle = "rgba(255, 235, 59, 0.25)";
  ctx.fill();
  ctx.strokeStyle = "rgba(255, 200, 0, 0.8)";
  ctx.lineWidth = 2;
  ctx.stroke();
}

function dibuixar() {
  if (!estat) {
    return;
  }

  const { lladre, guardes } = posicionsInterpolades();

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#efe7d2";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  const sortida = estat.sortida;
  ctx.fillStyle = "#7bc67b";
  ctx.fillRect(sortida[0], sortida[1], sortida[2], sortida[3]);
  ctx.strokeStyle = "#2f6b2f";
  ctx.lineWidth = 2;
  ctx.strokeRect(sortida[0], sortida[1], sortida[2], sortida[3]);

  ctx.fillStyle = "#666666";
  for (const paret of estat.parets) {
    ctx.fillRect(paret[0], paret[1], paret[2], paret[3]);
  }

  for (const obra of estat.obres) {
    if (!obra.robada) {
      dibuixarRectangleCentre(obra.x, obra.y, 20, "#d4a017");
      ctx.strokeStyle = "#8a6508";
      ctx.lineWidth = 1;
      ctx.strokeRect(obra.x - 10, obra.y - 10, 20, 20);
    }
  }

  for (const guarda of guardes) {
    dibuixarConVisio(guarda);
  }
  for (const guarda of guardes) {
    dibuixarRectangleCentre(guarda.x, guarda.y, 20, "#c0392b");
  }
  dibuixarRectangleCentre(lladre.x, lladre.y, 20, "#2c3e50");

  ctx.fillStyle = "#1a1a1a";
  ctx.font = "20px Arial";
  ctx.fillText(estat.marcador.obres_text, 840, 30);
  ctx.fillText(estat.marcador.temps_text, 840, 58);

  if (estat.resultat !== "en_curs") {
    ctx.fillStyle = "rgba(0, 0, 0, 0.55)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 56px Arial";
    ctx.textAlign = "center";
    ctx.fillText(estat.missatge, canvas.width / 2, canvas.height / 2);
    ctx.textAlign = "start";
  }
}

function bucleDibuix() {
  dibuixar();
  requestAnimationFrame(bucleDibuix);
}

async function iniciar() {
  await carregarRanquing();
  await reiniciar();
  bucle();
  requestAnimationFrame(bucleDibuix);
}

iniciar();
