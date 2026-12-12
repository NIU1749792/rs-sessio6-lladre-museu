const canvas = document.getElementById("joc");
const ctx = canvas.getContext("2d");
const teclesPremudes = new Set();
const teclesFletxa = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"];
let estat = null;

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
  dibuixar();
}

async function pas() {
  const resposta = await fetch("/api/pas", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ tecles: Array.from(teclesPremudes) }),
  });
  estat = await resposta.json();
  dibuixar();
}

async function bucle() {
  const inici = Date.now();
  try {
    await pas();
  } finally {
    const espera = Math.max(0, 50 - (Date.now() - inici));
    setTimeout(bucle, espera);
  }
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

  dibuixarConVisio(estat.guarda);
  dibuixarRectangleCentre(estat.guarda.x, estat.guarda.y, 20, "#c0392b");
  dibuixarRectangleCentre(estat.lladre.x, estat.lladre.y, 20, "#2c3e50");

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

async function iniciar() {
  await reiniciar();
  bucle();
}

iniciar();
