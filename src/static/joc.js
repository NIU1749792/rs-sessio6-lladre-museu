const canvas = document.getElementById("joc");
const ctx = canvas.getContext("2d");
const zonaDesar = document.getElementById("zona-desar");
const formulariRanquing = document.getElementById("formulari-ranquing");
const campNom = document.getElementById("nom");
const botoDesar = document.getElementById("boto-desar");
const missatgeRanquing = document.getElementById("missatge-ranquing");
const cosRanquing = document.getElementById("cos-ranquing");
const marcadorObres = document.getElementById("marcador-obres");
const marcadorTemps = document.getElementById("marcador-temps");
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
  marcadorObres.textContent = estat.marcador.obres_text;
  marcadorTemps.textContent = estat.marcador.temps_text;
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

function dibuixarRectangleRodonejat(x, y, amplada, alcada, radi) {
  const r = Math.min(radi, amplada / 2, alcada / 2);
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + amplada - r, y);
  ctx.quadraticCurveTo(x + amplada, y, x + amplada, y + r);
  ctx.lineTo(x + amplada, y + alcada - r);
  ctx.quadraticCurveTo(x + amplada, y + alcada, x + amplada - r, y + alcada);
  ctx.lineTo(x + r, y + alcada);
  ctx.quadraticCurveTo(x, y + alcada, x, y + alcada - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

function dibuixarTerra() {
  const mida = 50;
  for (let y = 0; y < canvas.height; y += mida) {
    for (let x = 0; x < canvas.width; x += mida) {
      const clara = (x / mida + y / mida) % 2 === 0;
      ctx.fillStyle = clara ? "#efe6d1" : "#e8dcc3";
      ctx.fillRect(x, y, mida, mida);
    }
  }
  ctx.strokeStyle = "rgba(125, 112, 88, 0.35)";
  ctx.lineWidth = 1;
  for (let x = 0; x <= canvas.width; x += mida) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, canvas.height);
    ctx.stroke();
  }
  for (let y = 0; y <= canvas.height; y += mida) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(canvas.width, y);
    ctx.stroke();
  }
}

function dibuixarParet(paret) {
  const [x, y, amplada, alcada] = paret;
  ctx.fillStyle = "#9c9284";
  ctx.fillRect(x, y, amplada, alcada);
  ctx.strokeStyle = "#4f473d";
  ctx.lineWidth = 2;
  ctx.strokeRect(x + 1, y + 1, amplada - 2, alcada - 2);
  ctx.strokeStyle = "rgba(255, 255, 255, 0.22)";
  ctx.lineWidth = 1;
  if (amplada >= alcada) {
    for (let offset = 20; offset < amplada; offset += 20) {
      ctx.beginPath();
      ctx.moveTo(x + offset, y + 3);
      ctx.lineTo(x + offset, y + alcada - 3);
      ctx.stroke();
    }
  } else {
    for (let offset = 20; offset < alcada; offset += 20) {
      ctx.beginPath();
      ctx.moveTo(x + 3, y + offset);
      ctx.lineTo(x + amplada - 3, y + offset);
      ctx.stroke();
    }
  }
}

function dibuixarSortida(sortida) {
  const [x, y, amplada, alcada] = sortida;
  ctx.fillStyle = "#3f8f4f";
  ctx.fillRect(x, y, amplada, alcada);
  ctx.strokeStyle = "#1f4f2c";
  ctx.lineWidth = 3;
  ctx.strokeRect(x + 1.5, y + 1.5, amplada - 3, alcada - 3);
  ctx.strokeStyle = "#246238";
  ctx.lineWidth = 1;
  ctx.strokeRect(x + 9, y + 9, amplada - 18, alcada - 18);
  ctx.fillStyle = "#f5c542";
  ctx.beginPath();
  ctx.arc(x + amplada - 13, y + alcada / 2, 3, 0, Math.PI * 2);
  ctx.fill();
  ctx.save();
  ctx.fillStyle = "#1f4f2c";
  ctx.font = "bold 12px Arial";
  ctx.textAlign = "center";
  ctx.fillText("SORTIDA", x + amplada / 2, y - 5);
  ctx.restore();
}

function dibuixarObra(obra) {
  const x = obra.x;
  const y = obra.y;
  ctx.fillStyle = "#c9a227";
  ctx.fillRect(x - 14, y - 14, 28, 28);
  ctx.strokeStyle = "#7a5a12";
  ctx.lineWidth = 2;
  ctx.strokeRect(x - 13, y - 13, 26, 26);
  ctx.fillStyle = "#8fc6d9";
  ctx.fillRect(x - 9, y - 9, 18, 9);
  ctx.fillStyle = "#5f8f4e";
  ctx.fillRect(x - 9, y, 18, 9);
  ctx.fillStyle = "#365f37";
  ctx.beginPath();
  ctx.moveTo(x - 9, y);
  ctx.lineTo(x - 3, y - 5);
  ctx.lineTo(x + 3, y);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = "#f2d36b";
  ctx.beginPath();
  ctx.arc(x + 4, y - 5, 2, 0, Math.PI * 2);
  ctx.fill();
}

function dibuixarLladre(lladre) {
  const x = lladre.x;
  const y = lladre.y;
  ctx.fillStyle = "#8a5a2b";
  ctx.beginPath();
  ctx.ellipse(x + 8, y + 6, 6, 5, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#573716";
  ctx.lineWidth = 1;
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(x + 6, y + 1);
  ctx.lineTo(x + 8, y + 3);
  ctx.stroke();
  ctx.fillStyle = "#1f2937";
  ctx.beginPath();
  ctx.arc(x, y - 6, 6.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#111827";
  dibuixarRectangleRodonejat(x - 7, y - 3, 14, 16, 5);
  ctx.fill();
  ctx.fillStyle = "#0b1220";
  ctx.fillRect(x - 6.5, y - 9, 13, 4.5);
  ctx.fillStyle = "#e5e7eb";
  ctx.beginPath();
  ctx.arc(x - 3, y - 6.7, 1.4, 0, Math.PI * 2);
  ctx.arc(x + 3, y - 6.7, 1.4, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#111827";
  ctx.fillRect(x - 5, y + 11, 4, 3);
  ctx.fillRect(x + 1, y + 11, 4, 3);
}

function dibuixarGuarda(guarda) {
  const direccio = guarda.direccio || [1, 0];
  const angle = Math.atan2(direccio[1], direccio[0]);
  ctx.save();
  ctx.translate(guarda.x, guarda.y);
  ctx.rotate(angle);
  ctx.fillStyle = "rgba(255, 220, 80, 0.25)";
  ctx.beginPath();
  ctx.arc(9, 4, 4.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#2e5f9e";
  ctx.beginPath();
  ctx.ellipse(-1, 0, 8, 7, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#17395f";
  ctx.lineWidth = 1.5;
  ctx.stroke();
  ctx.strokeStyle = "#1d4a7a";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(5, -5);
  ctx.lineTo(8, -5);
  ctx.moveTo(5, 5);
  ctx.lineTo(8, 5);
  ctx.stroke();
  ctx.fillStyle = "#e8c39e";
  ctx.beginPath();
  ctx.arc(4, 0, 2.6, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#1d3f6e";
  ctx.beginPath();
  ctx.arc(2.5, 0, 4.8, Math.PI / 2, (Math.PI * 3) / 2);
  ctx.closePath();
  ctx.fill();
  ctx.strokeStyle = "#0f2a4d";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(4, -4.6);
  ctx.lineTo(8, 0);
  ctx.lineTo(4, 4.6);
  ctx.stroke();
  ctx.strokeStyle = "#333333";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(6, 4);
  ctx.lineTo(8, 4);
  ctx.stroke();
  ctx.fillStyle = "#f4c542";
  ctx.beginPath();
  ctx.arc(9, 4, 2.8, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#8a6508";
  ctx.lineWidth = 1;
  ctx.stroke();
  ctx.restore();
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
  dibuixarTerra();
  dibuixarSortida(estat.sortida);

  for (const paret of estat.parets) {
    dibuixarParet(paret);
  }

  for (const obra of estat.obres) {
    if (!obra.robada) {
      dibuixarObra(obra);
    }
  }

  for (const guarda of guardes) {
    dibuixarConVisio(guarda);
  }
  for (const guarda of guardes) {
    dibuixarGuarda(guarda);
  }
  dibuixarLladre(lladre);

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
