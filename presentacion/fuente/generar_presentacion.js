// Genera presentacion/Trabajo2_EFE_Alameda.pptx (18 láminas, 16:9, identidad visual UTEM).
//
// Uso (desde presentacion/fuente):  npm install  y luego  node generar_presentacion.js
//
// Todas las cifras salen del README (secciones 4–8) o de los CSV de resultados/. Los gráficos PNG son los que
// genera src/graficos.py. Identidad visual según el Manual de Identidad Visual UTEM 2026
// (https://www.utem.cl/universidad/presentacion/identidad/):
//   - Colores institucionales: azul #004EAA (Pantone 2145) y verde #78BF26 (Pantone 368), más el blanco (cap. 4.1).
//     Complementario: azul oscuro #0B2341 (Pantone 289, cap. 4.4), usado como fondo saturado de portada y cierre.
//   - Tipografía para uso ofimático: Calibri (cap. 5.3 y cuadro 5.5).
//   - Logo: versión compacta en colores institucionales sobre fondo blanco; sobre fondo saturado, la heráldica en
//     blanco (cap. 4.6, fig. 6). Ambos se extrajeron como vectores del manual (logos/*.svg) sin deformarlos.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const RAIZ = path.join(__dirname, "..", "..");
const RES = (n) => path.join(RAIZ, "resultados", n);
const LOGO_COLOR = path.join(__dirname, "logos", "logo_utem_color.png");          // 1074 × 1584
const LOGO_OSCURO = path.join(__dirname, "logos", "logo_utem_fondo_oscuro.png");  // 520 × 767
const SALIDA = path.join(RAIZ, "presentacion", "Trabajo2_EFE_Alameda.pptx");

const AZUL = "004EAA", VERDE = "78BF26", OSCURO = "0B2341", BLANCO = "FFFFFF";
const TINTE = "EEF3FA", GRIS = "5B6878", GRIS_CLARO = "D5DDE8", CELESTE = "9CC3EE", ROJO = "C8102E";
const FUENTE = "Calibri";

const THEME = {
  name: "UTEM 2026",
  headFontFace: FUENTE,
  bodyFontFace: FUENTE,
  colors: { dk1: OSCURO, lt1: BLANCO, dk2: AZUL, lt2: TINTE, accent1: AZUL, accent2: VERDE, accent3: OSCURO,
            accent4: "8A97A8", accent5: ROJO, accent6: CELESTE, hlink: AZUL, folHlink: OSCURO },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13,333" × 7,5"
pres.theme = { headFontFace: FUENTE, bodyFontFace: FUENTE };
pres.author = "Renato Moyano y Sebastián Ramírez";
pres.company = "Universidad Tecnológica Metropolitana";
pres.title = "Colas en Estación Alameda: Tren Nos y Alameda–Rancagua";
pres.subject = "INFB8091 Desempeño de Sistemas · Trabajo 2";

const W = 13.333, M = 0.6;
const PIE = "INFB8091 Desempeño de Sistemas · Trabajo 2 · Estación Alameda (EFE)";

// ---------------------------------------------------------------------------------------------------------
// Diseños (layouts)
// ---------------------------------------------------------------------------------------------------------
pres.defineSlideMaster({
  title: "UTEM_CONTENIDO",
  background: { color: BLANCO },
  objects: [
    { image: { path: LOGO_COLOR, x: 12.36, y: 6.62, w: 0.42, h: 0.42 * 1584 / 1074, altText: "Logo UTEM" } },
    { text: { text: PIE, options: { x: M, y: 6.98, w: 8, h: 0.3, fontFace: FUENTE, fontSize: 10, color: GRIS, margin: 0 } } },
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.36, w: 10.1, h: 0.75, fontFace: FUENTE,
                                fontSize: 34, bold: true, color: OSCURO, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "mensaje", type: "body", x: M, y: 1.1, w: 12.1, h: 0.5, fontFace: FUENTE,
                                fontSize: 18, color: AZUL, valign: "top", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 11.2, y: 6.98, w: 0.9, h: 0.3, fontFace: FUENTE, fontSize: 10, color: GRIS, align: "right" },
});

pres.defineSlideMaster({
  title: "UTEM_OSCURO",
  background: { color: OSCURO },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.45, w: 10.2, h: 0.8, fontFace: FUENTE,
                                fontSize: 36, bold: true, color: BLANCO, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 11.2, y: 6.98, w: 0.9, h: 0.3, fontFace: FUENTE, fontSize: 10, color: CELESTE, align: "right" },
});

// ---------------------------------------------------------------------------------------------------------
// Ayudas de composición
// ---------------------------------------------------------------------------------------------------------
// Espacios no separables para que una cifra no quede separada de su unidad ("95 %", "g = 10 %", "15,5 pax/min").
function nb(t) {
  return t.replace(/ %/g, " %")
    .replace(/(^|[\s(])([fgsmλρμL]|Lq|Wq) = /g, "$1$2 = ")
    .replace(/≈ /g, "≈ ").replace(/ × (\d)/g, " × $1").replace(/(\d) ≈ /g, "$1 ≈ ")
    .replace(/(\d) (pax\/min|min|M\/día|M|s|h)(?=[\s).,;:]|$)/g, "$1 $2");
}
function nbRuns(x) {
  if (typeof x === "string") return nb(x);
  if (Array.isArray(x)) return x.map((r) => (typeof r === "object" && r.text !== undefined ? { ...r, text: nb(r.text) } : r));
  return x;
}
let parchado = false;
function parchar(slide) {
  if (parchado) return;
  const proto = Object.getPrototypeOf(slide);
  const original = proto.addText;
  proto.addText = function (texto, opciones) { return original.call(this, nbRuns(texto), opciones); };
  parchado = true;
}

function expone(slide, quien, oscuro = false) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.9, y: 0.5, w: 1.88, h: 0.44, rectRadius: 0.22,
    fill: { color: oscuro ? AZUL : TINTE }, line: { color: oscuro ? AZUL : TINTE }, objectName: "Expone" });
  slide.addText([{ text: "Expone: ", options: { color: oscuro ? CELESTE : GRIS } },
                 { text: quien, options: { bold: true, color: oscuro ? BLANCO : OSCURO } }],
    { x: 10.9, y: 0.5, w: 1.88, h: 0.44, fontSize: 13, align: "center", valign: "middle", margin: 0, isTextBox: true });
}

function tarjeta(slide, x, y, w, h, opciones = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: opciones.color || TINTE },
    line: { color: opciones.borde || opciones.color || TINTE, width: opciones.borde ? 1.25 : 0.75 },
    objectName: opciones.nombre || "Tarjeta" });
}

function numero(slide, x, y, n, color = AZUL, d = 0.5) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color }, objectName: `Número ${n}` });
  slide.addText(String(n), { x, y, w: d, h: d, fontSize: d > 0.45 ? 18 : 14, bold: true, color: BLANCO,
    align: "center", valign: "middle", margin: 0, isTextBox: true });
}

// Cifra grande con su etiqueta debajo.
function cifra(slide, x, y, w, valor, etiqueta, color = AZUL, tam = 40) {
  slide.addText(valor, { x, y, w, h: tam / 60, fontSize: tam, bold: true, color, margin: 0, valign: "bottom", isTextBox: true });
  slide.addText(etiqueta, { x, y: y + tam / 60 + 0.05, w, h: 0.75, fontSize: 14, color: OSCURO, margin: 0, valign: "top",
    isTextBox: true });
}

function imagen(slide, archivo, x, y, w, alt, h = null) {
  const tam = { "01_red_colas.png": [1773, 783], "02_base_estaciones.png": [2228, 853], "03_base_trenes.png": [2073, 871],
    "04_prueba_carga.png": [2191, 1470], "05_limites_escenarios.png": [2523, 916], "06_comparacion_formulas.png": [2073, 871],
    "07_escenarios.png": [2673, 966], "08_economia.png": [2665, 970], "09_sensibilidad.png": [3325, 1094] }[archivo];
  if (h !== null) w = h * tam[0] / tam[1];
  slide.addImage({ path: RES(archivo), x, y, w, h: w * tam[1] / tam[0], altText: alt });
  return w * tam[1] / tam[0];
}

const CELDA = { fontFace: FUENTE, fontSize: 13, color: OSCURO, valign: "middle", margin: [2, 5, 2, 5] };
function tabla(slide, filas, x, y, w, anchos, opciones = {}) {
  const fs = opciones.fontSize || 13;
  const rows = filas.map((fila, i) => fila.map((c) => {
    const celda = typeof c === "object" ? c : { text: String(c) };
    const base = i === 0
      ? { bold: true, color: BLANCO, fill: { color: OSCURO } }
      : { fill: { color: i % 2 ? BLANCO : "F6F8FC" } };
    return { text: nb(celda.text), options: { ...CELDA, fontSize: fs, ...base, ...(celda.options || {}) } };
  }));
  slide.addTable(rows, { x, y, w, colW: anchos, border: { type: "solid", pt: 0.75, color: GRIS_CLARO },
    rowH: opciones.rowH || 0.36, autoPage: false });
}

const destacar = (text, extra = {}) => ({ text, options: { bold: true, color: AZUL, ...extra } });

function contenido(seccion, titulo, mensaje, quien) {
  const s = pres.addSlide({ masterName: "UTEM_CONTENIDO", sectionTitle: seccion });
  parchar(s);
  s.addText(titulo, { placeholder: "title" });
  if (mensaje) s.addText(mensaje, { placeholder: "mensaje" });
  expone(s, quien);
  return s;
}

// ---------------------------------------------------------------------------------------------------------
// 1 · Portada
// ---------------------------------------------------------------------------------------------------------
pres.addSection({ title: "Problema y diseño" });
let s = pres.addSlide({ masterName: "UTEM_OSCURO", sectionTitle: "Problema y diseño" });
parchar(s);
s.addText("INFB8091 · DESEMPEÑO DE SISTEMAS · TRABAJO 2", { x: M, y: 1.35, w: 8.6, h: 0.4, fontSize: 16, bold: true,
  color: VERDE, charSpacing: 2, margin: 0, isTextBox: true });
s.addText("Colas en Estación Alameda", { x: M, y: 1.85, w: 8.8, h: 1.0, fontSize: 48, bold: true, color: BLANCO,
  margin: 0, isTextBox: true });
s.addText("Simulación con CIW de la punta tarde de un día hábil: boletería, torniquetes y andenes del Tren Nos y del servicio Alameda–Rancagua",
  { x: M, y: 2.9, w: 8.4, h: 1.0, fontSize: 20, color: CELESTE, margin: 0, valign: "top", isTextBox: true });
s.addText([{ text: "Renato Moyano · Sebastián Ramírez", options: { bold: true, color: BLANCO, fontSize: 20, breakLine: true } },
           { text: "Universidad Tecnológica Metropolitana · Diciembre 2026", options: { color: CELESTE, fontSize: 15 } }],
  { x: M, y: 4.55, w: 8.4, h: 0.9, margin: 0, valign: "top", isTextBox: true });
s.addText("Repositorio: github.com/FiruKitsune/desempeno-trabajo-2-efe", { x: M, y: 6.6, w: 8.4, h: 0.35, fontSize: 13,
  color: CELESTE, margin: 0, isTextBox: true });
s.addImage({ path: LOGO_OSCURO, x: 9.75, y: 1.35, w: 2.55, h: 2.55 * 767 / 520, altText: "Logo UTEM" });
s.addNotes(`[Renato · 1 min]
Buenos días. Somos Renato Moyano y Sebastián Ramírez. Modelamos las colas de la Estación Alameda en la punta de la tarde de un día hábil, para los dos servicios que salen de ahí hacia el sur: el Tren Nos y el Alameda–Rancagua.
Usamos la librería CIW de Python, como pide el enunciado. La presentación sigue los cuatro puntos exigidos: el problema, las decisiones de diseño, la evidencia de que cumplimos cada requisito y la justificación de los supuestos y cálculos.
Yo presento el problema, el modelo, los resultados del caso base, la economía y la evidencia de cumplimiento; Sebastián presenta los parámetros, la implementación en CIW, las pruebas de carga, las mejoras, la sensibilidad y las conclusiones.`);

// ---------------------------------------------------------------------------------------------------------
// 2 · El problema
// ---------------------------------------------------------------------------------------------------------
s = contenido("Problema y diseño", "El problema",
  "En la tarde, quien va a Rancagua puede pasar por tres filas, y su espera la decide un itinerario irregular", "Renato");
const pasos = [["Boletería", "Solo Rancagua: quien recarga su tarjeta. Atienden 2 de 4 boleterías"],
               ["Torniquetes", "Accesos separados: 10 para Rancagua y 6 para el Nos"],
               ["Andén", "Espera hasta que el tren abre sus puertas y sube si hay espacio"]];
pasos.forEach(([t, d], i) => {
  const y = 1.95 + i * 1.32;
  tarjeta(s, M, y, 6.2, 1.12);
  numero(s, M + 0.25, y + 0.31, i + 1);
  s.addText([{ text: t, options: { bold: true, fontSize: 19, color: OSCURO, breakLine: true } },
             { text: d, options: { fontSize: 15, color: OSCURO } }],
    { x: M + 0.95, y: y + 0.08, w: 5.1, h: 0.96, margin: 0, valign: "middle", isTextBox: true });
});
cifra(s, 7.35, 1.85, 2.6, "30.000", "pasajeros al día en el Alameda–Rancagua (récord 30.670, abr-2026)");
cifra(s, 10.2, 1.85, 2.6, "5–40 min", "entre salidas a Rancagua: itinerario irregular", AZUL);
cifra(s, 7.35, 3.6, 2.6, "6 min", "frecuencia del Tren Nos en punta", VERDE);
cifra(s, 10.2, 3.6, 2.6, "17:30–20:30", "ventana simulada (punta tarde)", VERDE, 30);
tarjeta(s, 7.35, 5.12, 5.38, 1.3, { color: BLANCO, borde: AZUL });
s.addText([{ text: "Pregunta: ", options: { bold: true, color: AZUL } },
           { text: "¿cuántas boleterías abrir, si conviene la tarjeta bancaria o una salida extra a las 19:20, y qué capacidad hace falta para que la espera sea aceptable y el servicio mantenga margen, hoy y con 20 % más de demanda?" }],
  { x: 7.5, y: 5.18, w: 5.1, h: 1.18, fontSize: 14, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
s.addNotes(`[Renato · 1,5 min]
El sistema real: en la tarde, quien sale de Alameda hacia Rancagua puede hacer hasta tres filas. Primero la boletería, solo si necesita recargar; hay 4 boleterías pero en la práctica atienden 2. Después los torniquetes: el Nos y Rancagua tienen accesos y tarjetas separados. Y al final el andén, donde se espera a que el tren abra puertas.
El dato clave es que el itinerario a Rancagua es irregular: hay salidas cada 5 minutos y huecos de 40. El Tren Nos, en cambio, sale cada 6 minutos.
La demanda: el servicio a Rancagua tuvo un récord de 30.670 pasajeros en un día en abril de 2026; usamos 30.000.
La pregunta que respondemos está en el recuadro: cuántas boleterías abrir, si conviene la tarjeta bancaria o una salida extra a las 19:20, y qué capacidad hace falta, hoy y con 20 % más de demanda, sin perder el margen del servicio.`);

// ---------------------------------------------------------------------------------------------------------
// 3 · Red de colas
// ---------------------------------------------------------------------------------------------------------
s = contenido("Problema y diseño", "La red de colas",
  "Cinco estaciones de trabajo en dos subredes: colas en serie y estaciones con varios servidores", "Renato");
imagen(s, "01_red_colas.png", M, 1.8, 7.7, "Diagrama de la red de colas: boletería, torniquetes y andén de Rancagua; torniquetes y andén del Nos");
const req = [
  ["≥ 2 colas en serie", "Boletería → torniquetes → andén (Rancagua) y torniquetes → andén (Nos)", VERDE],
  ["≥ 1 cola con s ≥ 3", "Torniquetes: s = 10 (Rancagua) y s = 6 (Nos). Andenes: 6 y 8 puertas", VERDE],
  ["4 clases de pasajero", "Recarga (f = 4,0 %), Tarjeta EFE, Bancaria (g = 10 %) y Nos", AZUL],
];
req.forEach(([t, d, c], i) => {
  const y = 1.85 + i * 1.18;
  tarjeta(s, 8.6, y, 4.13, 1.02);
  s.addShape(pres.shapes.OVAL, { x: 8.78, y: y + 0.32, w: 0.38, h: 0.38, fill: { color: c }, line: { color: c }, objectName: "Marca" });
  s.addText("✓", { x: 8.78, y: y + 0.32, w: 0.38, h: 0.38, fontSize: 14, bold: true, color: BLANCO, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText([{ text: t, options: { bold: true, fontSize: 16, breakLine: true } }, { text: d, options: { fontSize: 13.5 } }],
    { x: 9.3, y: y + 0.06, w: 3.33, h: 0.9, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
});
tabla(s, [["Estación", "Servidores", "Tiempo de servicio"],
          ["Boletería R", "2 (de 4)", "Triangular(0,5; 1; 4) min"],
          ["Torniquetes R", "10", "Triangular(1; 2; 5) s · bancaria (2; 3; 7) s"],
          ["Andén R", "6 puertas, solo con tren abierto", "Uniforme(1,2; 2,4) s por pasajero"]],
  M, 5.35, 12.13, [2.4, 3.9, 5.83], { fontSize: 13, rowH: 0.31 });
s.addNotes(`[Renato · 1,5 min]
Así modelamos el sistema: una red de 5 nodos en dos subredes independientes, porque los accesos del Nos y de Rancagua están separados.
En Rancagua hay tres colas en serie: boletería, torniquetes y andén. En el Nos, dos: torniquetes y andén. Eso cumple el requisito de al menos dos colas en serie.
El requisito de al menos una cola con 3 o más servidores lo cumplen los torniquetes, con 10 en Rancagua y 6 en el Nos, y los andenes, donde cada puerta del tren es un servidor.
Hay 4 clases de pasajero: quien recarga en boletería (4 % de los de Rancagua), quien ya tiene su tarjeta EFE cargada, quien paga con tarjeta bancaria (10 %) y los del Nos.
Abajo están los tiempos de servicio de la subred de Rancagua; el detalle de cada parámetro lo explica Sebastián más adelante.`);

// ---------------------------------------------------------------------------------------------------------
// 4 · Decisiones de diseño
// ---------------------------------------------------------------------------------------------------------
s = contenido("Problema y diseño", "Decisiones de diseño",
  "Cada decisión responde a algo que se observa en la estación", "Renato");
const decisiones = [
  ["Demanda variable", "Llegadas Poisson no homogéneas por bloques de 30 min (PoissonIntervals), con peak 18:30–19:30"],
  ["Servicio no exponencial", "Triangular para recarga y validación; Uniforme para subir al tren por cada puerta"],
  ["Andén = servidor intermitente", "ciw.Schedule por réplica: las puertas atienden solo mientras el próximo tren está abierto"],
  ["Capacidad por tren", "717 pasajeros (Rancagua) y 1.024 (Nos doble). Si no cabe, queda abajo y toma el siguiente"],
  ["Puertas aleatorias", "Cada tren llega Triangular(2; 15; 25) min antes de salir, con 2 vías y U(2; 4) min de descenso"],
  ["Medición", "17:30–20:30 tras 30 min de calentamiento; 30 réplicas, IC 95 %, semillas fijas comunes a todos los escenarios"],
];
decisiones.forEach(([t, d], i) => {
  const col = i % 2, fila = Math.floor(i / 2);
  const x = M + col * 6.17, y = 1.85 + fila * 1.6;
  tarjeta(s, x, y, 5.96, 1.42);
  numero(s, x + 0.22, y + 0.46, i + 1, i % 2 ? VERDE : AZUL);
  s.addText([{ text: t, options: { bold: true, fontSize: 17, breakLine: true } }, { text: d, options: { fontSize: 14 } }],
    { x: x + 0.9, y: y + 0.1, w: 4.9, h: 1.22, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
});
s.addNotes(`[Renato · 1,5 min]
Estas son las seis decisiones de diseño más importantes y por qué las tomamos.
Uno: la demanda no es constante; sube hasta un peak entre 18:30 y 19:30. Por eso usamos llegadas Poisson por bloques de media hora.
Dos: los tiempos de servicio no son exponenciales: una recarga dura entre medio minuto y 4, con moda de 1 minuto; por eso triangular.
Tres, la más importante: el andén. El "servidor" es la puerta del tren, y solo existe cuando el tren está en el andén con las puertas abiertas. Lo implementamos con un ciw.Schedule distinto en cada réplica.
Cuatro: el tren tiene capacidad finita; si no cabes, te quedas abajo y esperas el siguiente.
Cinco: la hora en que el tren abre puertas es aleatoria, porque hay atrasos y solo hay 2 vías.
Seis: medimos de 17:30 a 20:30 después de un calentamiento, con 30 réplicas e intervalos de confianza del 95 %.`);

// ---------------------------------------------------------------------------------------------------------
// 5 · Por qué no es un M/M/s
// ---------------------------------------------------------------------------------------------------------
s = contenido("Problema y diseño", "¿Por qué no basta una fórmula?",
  "En el peak la boletería recibe más de lo que atiende: M/M/2 da infinito, pero la fila real crece y se vacía", "Renato");
const razones = ["La demanda cambia cada 30 min: no hay estado estacionario",
                 "El servicio no es exponencial (recarga triangular, CV ≈ 0,5)",
                 "Los andenes tienen servidores que aparecen y desaparecen",
                 "Capacidad finita por tren, con arrastre al siguiente",
                 "Interesa el tiempo total hasta la salida y su p95"];
razones.forEach((r, i) => {
  const y = 1.9 + i * 0.93;
  numero(s, M, y + 0.12, i + 1, AZUL, 0.46);
  s.addText(r, { x: M + 0.65, y, w: 4.75, h: 0.72, fontSize: 15, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
});
tabla(s, [["Método (boletería)", "λ", "ρ", "Lq", "Wq (min)"],
          ["M/M/2 con λ promedio", "1,00", "0,92", "9,6", "9,6"],
          ["M/G/2 (Allen–Cunneen) con λ promedio", "1,00", "0,92", "5,7", "5,7"],
          [destacar("M/M/2 con λ del peak", { color: ROJO }), "1,29", destacar("1,18", { color: ROJO }), destacar("∞", { color: ROJO }), destacar("∞", { color: ROJO })],
          [destacar("Simulación CIW (30 réplicas)"), "1,00", "0,89", destacar("7,2 ± 1,6"), destacar("7,2 ± 1,5")]],
  6.0, 1.85, 6.73, [3.13, 0.75, 0.75, 1.0, 1.1], { fontSize: 13, rowH: 0.36 });
imagen(s, "06_comparacion_formulas.png", 6.0, 3.85, 6.73, "Fila de la boletería por bloque de 30 minutos: simulación contra M/M/2");
s.addNotes(`[Renato · 1,5 min]
El enunciado pide que el modelo no se pueda resolver fácilmente con las fórmulas del ramo. Lo comprobamos con la boletería, que es la cola más parecida a un M/M/s.
Con el λ promedio, la fórmula da un número que depende de cuál se elija: M/M/2 da 9,6 minutos y M/G/2 da 5,7. Con el λ de la hora peak, la utilización es 1,18: la fórmula da infinito.
La simulación da 7,2 minutos de espera promedio, con intervalo de confianza. La fila real no es infinita: crece durante la hora peak y se vacía cuando baja la demanda. El gráfico de abajo lo muestra bloque a bloque: la fila va atrasada respecto de la demanda, un efecto transitorio que ninguna fórmula estacionaria captura.
Y eso es solo la boletería: los andenes, con servidores que aparecen y desaparecen y capacidad finita, no tienen fórmula cerrada.`);

// ---------------------------------------------------------------------------------------------------------
// 6 · Origen de los datos
// ---------------------------------------------------------------------------------------------------------
pres.addSection({ title: "Parámetros y simulación" });
s = contenido("Parámetros y simulación", "De dónde sale cada dato",
  "Cada parámetro lleva una etiqueta de origen; los supuestos [S] se ponen a prueba en la sensibilidad", "Sebastián");
const etiquetas = [["[P]", "Fuente pública"], ["[A]", "App oficial EFE"], ["[O]", "Observado: un integrante viaja a diario"],
                   ["[S]", "Supuesto del grupo"], ["[C]", "Calculado o calibrado"]];
etiquetas.forEach(([e, d], i) => {
  const y = 1.9 + i * 0.93;
  tarjeta(s, M, y, 3.55, 0.78, { color: i === 3 ? "FCEFD9" : TINTE });
  s.addText([{ text: e + "  ", options: { bold: true, color: i === 3 ? "8A5A00" : AZUL, fontSize: 17 } },
             { text: d, options: { color: OSCURO, fontSize: 14 } }],
    { x: M + 0.18, y, w: 3.3, h: 0.78, margin: 0, valign: "middle", isTextBox: true });
});
tabla(s, [["Parámetro", "Valor", "Origen"],
          ["Demanda Rancagua", "30.000 pax/día (récord 30.670)", "[P]"],
          ["Salidas a Rancagua 17:05–21:20", "11 salidas, intervalos de 5 a 40 min", "[A]"],
          ["Capacidad por tren", "717 Rancagua · 1.024 Nos doble", "[P] + [O]"],
          ["Boleterías atendiendo · recarga", "2 de 4 · Triangular(0,5; 1; 4) min", "[O]"],
          ["Tren en andén antes de salir", "Triangular(2; 15; 25) min, 2 vías", "[O]"],
          ["Fracción que recarga f", "4,0 % (fila observada 5–20)", "[C]"],
          ["Tarjeta bancaria g · torniquetes Nos", "10 % · 6", "[S]"],
          ["Validación · puertas por tren", "1–5 s / 2–7 s · 6 y 8", "[S]"],
          ["Tarifa efectiva Rancagua", "$2.205 (mezcla de tramos y tipos)", "[C]"],
          ["Costo tren-km · valor del tiempo", "$9.000 · $3.000/h (MDSF 2025)", "[S]"]],
  4.45, 1.85, 8.28, [3.35, 3.68, 1.25], { fontSize: 13, rowH: 0.42 });
s.addNotes(`[Sebastián · 1,5 min]
Ahora la justificación de los parámetros. Cada dato del modelo lleva una etiqueta de origen.
P: fuentes públicas, como la prensa con el récord de pasajeros o la capacidad de los trenes. A: la app oficial de EFE, de donde sacamos el itinerario y las tarifas. O: observación directa, porque uno de nosotros viaja a diario entre Rancagua y Alameda; de ahí salen las 2 boleterías atendiendo, la fila de 5 a 20 personas y la ventana de puertas. S: supuestos del grupo, marcados en amarillo, que después ponemos a prueba en la sensibilidad. Y C: calculados o calibrados, como la fracción que recarga, que no se puede observar y la calibramos con la fila.
En la tabla están los más importantes; el detalle completo con todas las cuentas está en el README y en src/parametros.py.`);

// ---------------------------------------------------------------------------------------------------------
// 7 · λ, μ, T y s
// ---------------------------------------------------------------------------------------------------------
s = contenido("Parámetros y simulación", "Parámetros de entrada: λ, μ, T y s",
  "La demanda diaria se lleva a tasas por media hora; μ y s salen de lo observado en cada estación", "Sebastián");
tarjeta(s, M, 1.85, 5.6, 2.3);
s.addText([{ text: "Cuenta de λ (Rancagua)", options: { bold: true, fontSize: 17, color: OSCURO, breakLine: true } },
           { text: "30.000 pax/día × 0,50 (hacia el sur) × 0,75 (suben en Alameda) × 0,40 (en la punta)", options: { fontSize: 14, color: OSCURO, breakLine: true } },
           { text: "= 4.500 pasajeros en 180 min → ", options: { fontSize: 15, color: OSCURO } },
           { text: "λ = 25 pax/min", options: { fontSize: 19, bold: true, color: AZUL, breakLine: true } },
           { text: "Tren Nos: ≈ 6.570 pasajeros → λ = 36,5 pax/min", options: { fontSize: 14, color: OSCURO } }],
  { x: M + 0.25, y: 1.95, w: 5.15, h: 2.1, margin: 0, valign: "middle", paraSpaceAfter: 4, isTextBox: true });
tabla(s, [["Estación", "λ (pax/min)", "1/μ (media)", "s"],
          ["Boletería R", "1,00 (peak 1,29)", "1,83 min", "2"],
          ["Torniquetes R", "25,0", "2,7 s", "10"],
          ["Torniquetes N", "36,5", "2,7 s", "6"],
          ["Andén R · N", "25,0 · 36,5", "1,8 s por puerta", "6 · 8"]],
  M, 4.35, 5.6, [1.75, 1.6, 1.45, 0.8], { fontSize: 13, rowH: 0.36 });
s.addText("T: se mide de 17:30 a 20:30 (180 min) tras 30 min de calentamiento; 1/μ es la media de la distribución triangular o uniforme.",
  { x: M, y: 6.2, w: 5.6, h: 0.5, fontSize: 12, color: GRIS, margin: 0, valign: "top", isTextBox: true });
s.addChart(pres.charts.BAR, [
  { name: "Rancagua", labels: ["17:00*", "17:30", "18:00", "18:30", "19:00", "19:30", "20:00"], values: [16.2, 20.8, 25.4, 32.3, 32.3, 23.1, 16.2] },
  { name: "Tren Nos", labels: ["17:00*", "17:30", "18:00", "18:30", "19:00", "19:30", "20:00"], values: [23.6, 30.3, 37.1, 47.2, 47.2, 33.7, 23.6] },
], { x: 6.55, y: 1.8, w: 6.2, h: 4.9, barDir: "col", barGapWidthPct: 45, chartColors: [AZUL, VERDE],
     showTitle: true, title: "λ por bloque de 30 min (pax/min)", titleFontSize: 15, titleColor: OSCURO, titleFontFace: "+mn-lt",
     showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: OSCURO, dataLabelFormatCode: "0.0", dataLabelFontFace: "+mn-lt",
     showLegend: true, legendPos: "b", legendFontSize: 12, legendColor: OSCURO, legendFontFace: "+mn-lt",
     catAxisLabelColor: OSCURO, valAxisLabelColor: GRIS, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
     catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
     valGridLine: { color: "E3E8F0", size: 0.75 }, catGridLine: { style: "none" }, valAxisMinVal: 0, valAxisMaxVal: 60, valAxisMajorUnit: 10 });
s.addText("* bloque de calentamiento (no se mide). Peak 18:30–19:30: pesos 0,7 · 0,9 · 1,1 · 1,4 · 1,4 · 1,0 · 0,7",
  { x: 6.55, y: 6.62, w: 5.6, h: 0.3, fontSize: 10, color: GRIS, margin: 0, isTextBox: true });
s.addNotes(`[Sebastián · 1,5 min]
Estos son los parámetros que pide el enunciado: λ, μ, T y s.
λ: partimos de 30.000 pasajeros diarios a Rancagua. La mitad va hacia el sur, el 75 % sube en Alameda y el 40 % de esos viaja en la punta de la tarde. Eso da 4.500 pasajeros en 180 minutos: 25 pasajeros por minuto en promedio. Para el Nos, la misma lógica da 36,5.
Ese promedio se reparte por bloques de media hora con un perfil que tiene su peak entre 18:30 y 19:30, como se ve en el gráfico: en el peak llegan 32 pasajeros por minuto a Rancagua.
μ: es el inverso del tiempo medio de servicio. Una recarga dura en promedio 1,83 minutos; una validación, 2,7 segundos.
s: 2 boleterías, 10 y 6 torniquetes, y 6 u 8 puertas por tren.
T: medimos 180 minutos, de 17:30 a 20:30, después de media hora de calentamiento.`);

// ---------------------------------------------------------------------------------------------------------
// 8 · Implementación en CIW y validación
// ---------------------------------------------------------------------------------------------------------
s = contenido("Parámetros y simulación", "Implementación en CIW y validación",
  "Antes de confiar en el modelo, comprobamos que CIW reproduce la teoría en un caso que sí tiene fórmula", "Sebastián");
tarjeta(s, M, 1.85, 6.05, 4.75, { color: OSCURO });
s.addText([
  { text: "# andén: puertas solo con el próximo tren abierto", options: { color: VERDE, breakLine: true } },
  { text: "anden_R = ciw.Schedule(", options: { breakLine: true } },
  { text: "    numbers_of_servers=puertas_por_tramo,", options: { breakLine: true } },
  { text: "    shift_end_dates=fin_de_cada_tramo)", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "# llegadas: PoissonIntervals", options: { color: VERDE, breakLine: true } },
  { text: "# servicio: Triangular y Uniform", options: { color: VERDE, breakLine: true } },
  { text: "red = ciw.create_network(", options: { breakLine: true } },
  { text: "    arrival_distributions=llegadas,", options: { breakLine: true } },
  { text: "    service_distributions=servicios,", options: { breakLine: true } },
  { text: "    routing=ruteo,  # 4 clases", options: { breakLine: true } },
  { text: "    number_of_servers=[2, 10, anden_R, 6, anden_N])", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "# src/modelo.py · src/simulacion.py", options: { color: CELESTE } },
], { x: M + 0.25, y: 2.0, w: 5.65, h: 4.45, fontFace: "Courier New", fontSize: 13, color: BLANCO, margin: 0, valign: "top", isTextBox: true });
s.addText("Validación: M/M/3 en CIW contra Erlang C", { x: 7.0, y: 1.85, w: 5.73, h: 0.4, fontSize: 17, bold: true, color: OSCURO, margin: 0, isTextBox: true });
s.addText("λ = 1,5 · μ = 0,6 · ρ = 0,833 · 10 réplicas de 10.000 min", { x: 7.0, y: 2.25, w: 5.73, h: 0.35, fontSize: 13, color: GRIS, margin: 0, isTextBox: true });
tabla(s, [["Indicador", "Erlang C", "CIW (± IC 95 %)", "Error"],
          ["ρ", "0,8333", "0,8311 ± 0,0075", "−0,3 %"],
          ["Wq (min)", "2,341", "2,319 ± 0,172", "−0,9 %"],
          ["W (min)", "4,008", "3,982 ± 0,177", "−0,6 %"],
          ["Lq", "3,511", "3,478 ± 0,262", "−1,0 %"],
          ["L", "6,011", "5,971 ± 0,272", "−0,7 %"]],
  7.0, 2.7, 5.73, [1.35, 1.25, 2.1, 1.03], { fontSize: 13.5, rowH: 0.42 });
tarjeta(s, 7.0, 5.4, 5.73, 1.2);
s.addText([{ text: "Los cinco valores teóricos quedan dentro del IC 95 %. ", options: { bold: true, color: AZUL } },
           { text: "El simulador y la forma de medir W, L, Wq, Lq y ρ son correctos." }],
  { x: 7.2, y: 5.45, w: 5.35, h: 1.1, fontSize: 14.5, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
s.addNotes(`[Sebastián · 1,5 min]
La implementación está en src/modelo.py y src/simulacion.py. A la izquierda está lo central: la red se arma con ciw.create_network, con llegadas PoissonIntervals, servicios triangulares y uniformes, y ruteo para las 4 clases. El truco del andén es el ciw.Schedule: en cada tramo de tiempo, el número de servidores es la cantidad de puertas si el próximo tren está abierto, y cero si no.
Antes de usar el modelo lo validamos. Simulamos en CIW un M/M/3, que sí tiene fórmula, y lo comparamos con Erlang C. Los cinco indicadores, ρ, Wq, W, Lq y L, tienen errores de 1 % o menos y todos los valores teóricos quedan dentro del intervalo de confianza. Con eso sabemos que el simulador y nuestra forma de medir están bien.`);

// ---------------------------------------------------------------------------------------------------------
// 9 · Calibración de f
// ---------------------------------------------------------------------------------------------------------
s = contenido("Parámetros y simulación", "Calibración: ¿cuántos recargan?",
  "La fracción f no se puede observar: se elige la que reproduce la fila observada en la boletería", "Sebastián");
s.addChart(pres.charts.LINE, [
  { name: "Lq de la hora peak (simulado)", labels: ["3,0 %", "3,25 %", "3,5 %", "3,75 %", "4,0 %", "4,25 %", "4,5 %"], values: [2.4, 3.6, 4.8, 7.6, 9.6, 13.3, 16.1] },
  { name: "Fila observada: mínimo 5", labels: ["3,0 %", "3,25 %", "3,5 %", "3,75 %", "4,0 %", "4,25 %", "4,5 %"], values: [5, 5, 5, 5, 5, 5, 5] },
  { name: "Fila observada: máximo 20", labels: ["3,0 %", "3,25 %", "3,5 %", "3,75 %", "4,0 %", "4,25 %", "4,5 %"], values: [20, 20, 20, 20, 20, 20, 20] },
], { x: M, y: 1.8, w: 7.4, h: 4.9, chartColors: [AZUL, "8A97A8", "8A97A8"], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 9,
     showTitle: true, title: "Personas en la fila de la boletería (hora peak) según f", titleFontSize: 15, titleColor: OSCURO, titleFontFace: "+mn-lt",
     showLegend: true, legendPos: "b", legendFontSize: 12, legendColor: OSCURO, legendFontFace: "+mn-lt",
     catAxisLabelColor: OSCURO, valAxisLabelColor: GRIS, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
     catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", showCatAxisTitle: true, catAxisTitle: "Fracción de pasajeros que recarga (f)",
     catAxisTitleColor: GRIS, catAxisTitleFontSize: 12, valAxisMinVal: 0, valAxisMaxVal: 22,
     valGridLine: { color: "E3E8F0", size: 0.75 }, catGridLine: { style: "none" } });
cifra(s, 8.45, 1.85, 4.3, "f = 4,0 %", "≈ 1 de cada 25 pasajeros recarga (≈ 180 recargas en la punta)", AZUL, 40);
tarjeta(s, 8.45, 3.5, 4.28, 1.45);
s.addText([{ text: "Lq peak = 9,6 ± 1,8 personas", options: { bold: true, breakLine: true } },
           { text: "El 87 % de las réplicas queda dentro de la fila observada de 5 a 20 personas" }],
  { x: 8.65, y: 3.55, w: 3.9, h: 1.35, fontSize: 15, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
tarjeta(s, 8.45, 5.15, 4.28, 1.45, { color: BLANCO, borde: GRIS_CLARO });
s.addText([{ text: "La fórmula M/G/2 sugería ≈ 3 %: ", options: { bold: true } },
           { text: "subestima, porque el peak dura 1 hora y la fila no alcanza a llegar a régimen" }],
  { x: 8.65, y: 5.2, w: 3.9, h: 1.35, fontSize: 14, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
s.addNotes(`[Sebastián · 1,5 min]
Un parámetro que no se puede observar es la fracción de pasajeros que pasa por la boletería: no hay datos de cuántos recargan. Lo que sí observamos es la fila: en la tarde tiene entre 5 y 20 personas.
Entonces calibramos: simulamos distintos valores de f, de 3 % a 4,5 %, con 30 réplicas cada uno, y miramos el largo de la fila en la hora peak. Con f igual a 4 %, la fila promedio es 9,6 personas, justo al centro de lo observado, y el 87 % de las réplicas queda entre 5 y 20.
Eso equivale a que 1 de cada 25 pasajeros recarga, unas 180 recargas en la punta, que es coherente con viajeros diarios que recargan por semana o por mes.
Un detalle importante para la defensa: la fórmula M/G/2 sugería 3 %. Subestima porque el peak dura solo una hora y la fila nunca llega a régimen estacionario.`);

// ---------------------------------------------------------------------------------------------------------
// 10 · Caso base: W, L, Wq, Lq, ρ
// ---------------------------------------------------------------------------------------------------------
pres.addSection({ title: "Resultados y mejoras" });
s = contenido("Resultados y mejoras", "Caso base: W, L, Wq, Lq y ρ",
  "La boletería trabaja al límite; los torniquetes sobran; la espera larga es por el tren", "Renato");
tabla(s, [["Estación", "λ (pax/min)", "W (min)", "Wq (min)", "L", "Lq", "ρ", "ρ peak"],
          [destacar("Boletería R (s = 2)"), "1,00", "9,0", destacar("7,2 ± 1,5"), "9,0", "7,2", "0,89", destacar("0,98", { color: ROJO })],
          ["Torniquetes R (s = 10)", "25,0", "0,05", "0,00", "1,2", "0,0", "0,12", "0,15"],
          [destacar("Andén R (espera del tren)"), "25,0", "7,8", destacar("7,8 ± 1,1"), "196", "195", "0,29", "0,29"],
          ["Torniquetes N (s = 6)", "36,5", "0,04", "0,00", "1,6", "0,0", "0,27", "0,35"],
          ["Andén N", "36,5", "1,6", "1,6", "58", "56", "0,41", "0,52"]],
  M, 1.85, 12.13, [3.1, 1.35, 1.2, 1.55, 1.0, 1.0, 0.93, 2.0], { fontSize: 14, rowH: 0.42 });
const lecturas = [
  ["Boletería", "ρ peak 0,98: trabaja casi sin pausa. Espera 7,2 min en promedio y 16,3 min en el p95"],
  ["Torniquetes", "ρ ≤ 0,35 y Wq ≈ 0: hay holgura de sobra en los dos servicios"],
  ["Andén Rancagua", "Wq de 7,8 min y ≈ 195 personas esperando: la espera la define el horario del tren"],
];
lecturas.forEach(([t, d], i) => {
  const x = M + i * 4.1;
  tarjeta(s, x, 4.6, 3.93, 1.45);
  s.addText([{ text: t, options: { bold: true, fontSize: 16, color: AZUL, breakLine: true } }, { text: d, options: { fontSize: 14 } }],
    { x: x + 0.2, y: 4.65, w: 3.55, h: 1.35, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
});
s.addText([{ text: "Tiempo total hasta la salida del tren: ", options: { bold: true } },
           { text: "Rancagua con recarga 30,6 min (p95 60) · sin recarga 20,5 min · Tren Nos 3,0 min", options: { breakLine: true } },
           { text: "Control con la ley de Little en la boletería: ", options: { bold: true } }, { text: "L = λ·W = 1,00 × 9,0 ≈ 9,0" }],
  { x: M, y: 6.18, w: 12.13, h: 0.5, fontSize: 13, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
s.addNotes(`[Renato · 1,5 min]
Estos son los indicadores del caso base, promedio de 30 réplicas, en la ventana de 17:30 a 20:30.
La boletería es la estación más cargada: en la hora peak su utilización es 0,98. Un pasajero que recarga espera 7,2 minutos en promedio en la fila, y uno de cada veinte espera más de 16. La fila promedio es de 7 personas.
Los torniquetes no son problema: están ocupados menos del 35 % del tiempo y casi nadie espera.
En el andén de Rancagua la espera promedio es de 7,8 minutos y hay unas 195 personas esperando en promedio. Pero esa espera no es por un servidor ocupado: es esperar a que llegue el tren.
Abajo, el tiempo total desde que entras a la estación hasta que sale tu tren: 30,6 minutos si recargas, 20,5 si no, y 3 minutos en el Nos.
Como control, la ley de Little se cumple: en la boletería, L igual a λ por W da 9.`);

// ---------------------------------------------------------------------------------------------------------
// 11 · El cuello de botella: tren de 19:40
// ---------------------------------------------------------------------------------------------------------
s = contenido("Resultados y mejoras", "El cuello de botella es el itinerario",
  "Tras el hueco de 40 min en pleno peak, el tren de 19:40 no da abasto todos los días", "Renato");
imagen(s, "03_base_trenes.png", M, 1.8, 8.15, "Pasajeros que quieren subir a cada tren a Rancagua contra su capacidad de 717");
cifra(s, 9.15, 1.85, 3.6, "1.205", "pasajeros quieren subir al tren de 19:40, que lleva 717", ROJO, 40);
cifra(s, 9.15, 3.45, 3.6, "≈ 488", "quedan abajo en ese tren, en el 100 % de las réplicas", ROJO, 40);
cifra(s, 9.15, 5.05, 3.6, "≈ 1.000", "pasajeros (22 %) no suben a su primer tren en la punta", AZUL, 40);
s.addText("En cambio, ningún tren Nos pasa de ≈ 320 pasajeros para 1.024 lugares.", { x: M, y: 5.35, w: 8.15, h: 0.4,
  fontSize: 14, color: OSCURO, margin: 0, isTextBox: true });
tarjeta(s, M, 5.85, 8.15, 0.75);
s.addText([{ text: "Hallazgo principal: ", options: { bold: true, color: AZUL } },
           { text: "el problema no está dentro de la estación, sino en cómo están repartidas las salidas." }],
  { x: M + 0.2, y: 5.85, w: 7.8, h: 0.75, fontSize: 15, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
s.addNotes(`[Renato · 1,5 min]
Este es el hallazgo principal del trabajo. El gráfico muestra cuántos pasajeros quieren subir a cada tren a Rancagua, contra su capacidad de 717.
Entre las 19:00 y las 19:40 no sale ningún tren, justo en la hora peak. Entonces el tren de las 19:40 recibe a 1.205 pasajeros que quieren subir y solo caben 717: quedan unos 488 abajo, en todas las réplicas, o sea todos los días.
Esos pasajeros llenan el tren siguiente, que a su vez deja gente para el de después. En total, cerca de 1.000 pasajeros, el 22 %, no suben al primer tren que querían tomar.
El Tren Nos, en cambio, va holgado: ningún tren pasa de 320 pasajeros.
La conclusión es que el cuello de botella no está dentro de la estación, sino en el itinerario.`);

// ---------------------------------------------------------------------------------------------------------
// 12 · Pruebas de carga
// ---------------------------------------------------------------------------------------------------------
s = contenido("Resultados y mejoras", "Pruebas de carga: límites máximos",
  "Multiplicamos toda la demanda de ×0,5 a ×2,0: el tren a Rancagua ya está sobre su límite hoy", "Sebastián");
imagen(s, "04_prueba_carga.png", M, 1.75, null, "Prueba de carga del caso base: espera, utilización y pasajeros que quedan abajo según la demanda", 4.95);
tabla(s, [["Componente", "Satura si…", "Límite"],
          [destacar("Tren Rancagua", { color: ROJO }), "≥ 1 % queda abajo", destacar("×0,62", { color: ROJO })],
          ["Boletería", "Wq > 10 min o Lq > 20", destacar("×1,0")],
          ["Torniquetes R y N", "Wq > 0,5 min o ρ ≥ 0,95", "> ×2,0"],
          ["Trenes Nos", "≥ 1 % queda abajo", "> ×2,0"]],
  8.15, 1.85, 4.58, [1.5, 2.3, 0.78], { fontSize: 13, rowH: 0.46 });
tarjeta(s, 8.15, 4.35, 4.58, 2.25);
s.addText([{ text: "El itinerario actual solo funciona hasta ", options: {} },
           { text: "15,5 pax/min de media (20,0 en el peak)", options: { bold: true, color: AZUL } },
           { text: ": el 62 % de la demanda actual. La boletería llega a su límite justo hoy: con ×1,1 la espera sube a 13,2 min.", options: { breakLine: true } }],
  { x: 8.35, y: 4.42, w: 4.2, h: 2.1, fontSize: 14.5, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
s.addNotes(`[Sebastián · 1,5 min]
El enunciado pide pruebas de carga para encontrar límites máximos. Multiplicamos toda la demanda, de la mitad al doble, con 10 réplicas por punto.
Primero definimos cuándo un componente satura, y está en la tabla: la boletería si la espera pasa de 10 minutos o la fila de 20 personas, que es lo máximo observado; los torniquetes si la espera pasa de medio minuto o la utilización de 0,95; y los trenes si queda abajo el 1 % de los pasajeros o más.
El resultado: lo primero que falla es el tren a Rancagua, y falla ya con el 62 % de la demanda actual, unos 15,5 pasajeros por minuto. O sea, hoy ya está saturado.
La boletería llega a su límite justo en la demanda actual: con 10 % más, la espera sube a 13 minutos.
Torniquetes y Tren Nos aguantan más del doble de la demanda.`);

// ---------------------------------------------------------------------------------------------------------
// 13 · Escenarios de mejora
// ---------------------------------------------------------------------------------------------------------
s = contenido("Resultados y mejoras", "Mejoras propuestas y re-simuladas",
  "Siete escenarios contra la situación actual, con la demanda de hoy y con 20 % más (30 réplicas cada uno)", "Sebastián");
const escen = [["E1", "Abrir las 4 boleterías en punta"], ["E2", "Fomentar la tarjeta bancaria (f 4 % → 2 %)"],
               ["E3", "Salida extra a Rancagua a las 19:20"], ["E4", "E1 + E3"], ["E5", "E2 + E3"],
               ["E6a", "E4 + unidad doble en 18:00, 19:20 y 20:15"], ["E6b", "E4 + salidas 17:45, 19:10 y 20:00"]];
escen.forEach(([e, d], i) => {
  const y = 1.85 + i * 0.68;
  const clave = e === "E4" || e === "E6a";
  tarjeta(s, M, y, 4.3, 0.58, { color: clave ? "E7F3DA" : TINTE });
  s.addText([{ text: e + "  ", options: { bold: true, color: clave ? "3C6E0C" : AZUL } }, { text: d, options: { color: OSCURO } }],
    { x: M + 0.15, y, w: 4.1, h: 0.58, fontSize: 14, margin: 0, valign: "middle", isTextBox: true });
});
imagen(s, "07_escenarios.png", 5.15, 1.85, 7.58, "Comparación de escenarios con demanda actual y con 20 % más");
s.addText("Por qué ×1,2: Rancagua pasó de 29.070 pax/día (jul-2025) a 30.670 (abr-2026), ≈ +7,4 % al año: +20 % en unos 2,5 años.",
  { x: 5.15, y: 4.75, w: 7.58, h: 0.55, fontSize: 13, color: GRIS, margin: 0, valign: "top", isTextBox: true });
tarjeta(s, 5.15, 5.4, 7.58, 1.2);
s.addText([{ text: "Nuevos cuellos de botella: ", options: { bold: true, color: AZUL } },
           { text: "con E4 y ×1,2 se llenan otras salidas (18:00 ≈ 743, 19:20 ≈ 780 y 20:15 ≈ 852 para 717). E6a y E6b los resuelven: con ×1,2 ningún tren queda sobre su capacidad." }],
  { x: 5.35, y: 5.45, w: 7.2, h: 1.1, fontSize: 14, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
s.addNotes(`[Sebastián · 1,5 min]
Con el diagnóstico propusimos mejoras concretas, operativas y con su costo. E1 abre las 4 boleterías en punta. E2 fomenta pagar con tarjeta bancaria directo en el torniquete, para que menos gente pase por la boletería. E3 agrega una salida a Rancagua a las 19:20, justo en el hueco de 40 minutos. E4 y E5 combinan. Y E6 agrega capacidad para cuando la demanda crezca: E6a con unidades dobles en tres salidas, E6b con tres salidas más.
Re-simulamos cada escenario con 30 réplicas, con la demanda de hoy y con 20 % más, porque la demanda a Rancagua viene creciendo cerca de 7 % al año.
Al arreglar un cuello aparecen otros: con E4 y 20 % más de demanda se llenan las salidas de 18:00, 19:20 y 20:15. E6 está diseñado justamente para eso.`);

// ---------------------------------------------------------------------------------------------------------
// 14 · Antes / después
// ---------------------------------------------------------------------------------------------------------
s = contenido("Resultados y mejoras", "Antes y después",
  "La salida de las 19:20 casi elimina a los que quedan abajo; las boleterías extra eliminan la fila", "Sebastián");
const H = (t) => ({ text: t, options: { bold: true, color: BLANCO, fill: { color: OSCURO } } });
const E4c = (t) => ({ text: t, options: { bold: true, color: OSCURO, fill: { color: "E7F3DA" } } });
tabla(s, [[H("Indicador"), H("Hoy"), H("E1"), H("E3"), H("E4"), H("E6a"), H("E6b")],
          [{ text: "Demanda actual (×1,0)", options: { bold: true, color: AZUL, fill: { color: TINTE } } }, ...Array(6).fill({ text: "", options: { fill: { color: TINTE } } })],
          ["Wq boletería (min)", "7,2", "0,13", "7,3", E4c("0,14"), "0,14", "0,13"],
          ["Tiempo total Rancagua, media (min)", "21,0", "20,7", "12,0", E4c("11,6"), "11,6", "8,3"],
          ["Tiempo total Rancagua, p95 (min)", "47,6", "46,7", "28,2", E4c("27,5"), "27,5", "17,8"],
          ["Tiempo total con recarga (min)", "30,6", "22,8", "21,0", E4c("13,3"), "13,3", "10,0"],
          ["Pasajeros que quedan abajo", destacar("1.001", { color: ROJO }), "1.002", "9", E4c("5"), "0", "0"],
          ["Límite de carga (× demanda, grilla 0,1)", "0,6", "0,6", "1,0", E4c("1,1"), "1,3", "1,3"],
          [{ text: "Demanda ×1,2", options: { bold: true, color: AZUL, fill: { color: TINTE } } }, ...Array(6).fill({ text: "", options: { fill: { color: TINTE } } })],
          ["Tiempo total Rancagua, media (min)", "26,8", "26,2", "13,4", E4c("12,7"), "11,6", "8,3"],
          ["Pasajeros que quedan abajo", destacar("1.879", { color: ROJO }), "1.891", "247", E4c("270"), destacar("0"), destacar("0")],
          ["Trenes sobre su capacidad", "3", "3", "3", E4c("3"), destacar("0"), destacar("0")]],
  M, 1.85, 12.13, [4.33, 1.3, 1.3, 1.3, 1.3, 1.3, 1.3], { fontSize: 14, rowH: 0.395 });
s.addNotes(`[Sebastián · 1,5 min]
Esta es la comparación cuantitativa antes y después. Mostramos la situación actual, E1, E3, E4 y las dos variantes de E6; E2 y E5 quedan muy parecidos a E1 y E4 y están en el README.
Con la demanda actual: abrir las 4 boleterías baja la espera en boletería de 7,2 minutos a 0,13, pero no cambia nada para el 95 % que no recarga. La salida de las 19:20 es la que mueve todo: el tiempo total medio baja de 21 a 12 minutos y los que quedan abajo bajan de 1.001 a 9.
E4, que combina ambas, deja el tiempo en 11,6 minutos, 13,3 para quien recarga, y solo 5 pasajeros abajo. Su límite sube de 0,62 a 1,10 veces la demanda actual.
Con 20 % más de demanda, E4 vuelve a dejar unos 270 abajo y tres trenes sobre capacidad. E6a y E6b dejan cero.`);

// ---------------------------------------------------------------------------------------------------------
// 15 · Economía
// ---------------------------------------------------------------------------------------------------------
s = contenido("Resultados y mejoras", "Economía: ¿se paga la mejora?",
  "El servicio cubre sueldos y operación con margen, y E4 es el escenario de menor costo total", "Renato");
imagen(s, "08_economia.png", M, 1.75, 8.3, "Costos incrementales por escenario y sensibilidad del margen al costo por tren-km");
cifra(s, 9.25, 1.85, 3.5, "$66,15 M", "ingresos por día hábil (tarifa efectiva $2.205)", AZUL, 34);
cifra(s, 9.25, 3.15, 3.5, "31,9 %", "margen hoy · 29,6 % con E4", VERDE, 34);
cifra(s, 9.25, 4.45, 3.5, "−$0,59 M", "por día en costo total con E4 (≈ $148 M al año)", AZUL, 34);
tarjeta(s, M, 4.95, 8.3, 1.65);
s.addText([{ text: "Costo total = operación + espera ", options: { bold: true, color: AZUL } },
           { text: "(horas-pasajero × $3.000/h). E4 cuesta $1,51 M/día más de operación y ahorra $2,11 M/día de espera. E6a suma $3,54 M/día sobre E4: se justifica por nivel de servicio (nadie queda abajo), no por costo. El margen solo se anula sobre $13.100 por tren-km (supuesto $9.000).", options: {} }],
  { x: M + 0.2, y: 5.0, w: 7.9, h: 1.55, fontSize: 14, color: OSCURO, margin: 0, valign: "middle", isTextBox: true });
s.addNotes(`[Renato · 1,5 min]
El enunciado pide que el negocio sea factible: que los ingresos paguen sueldos y operación y dejen margen. Evaluamos el día hábil completo del servicio a Rancagua: 56 viajes de 82 kilómetros.
Con 30.000 pasajeros y una tarifa efectiva de 2.205 pesos, que sale de mezclar tramos, horarios y tipos de pasajero, los ingresos son 66 millones por día. Los costos incluyen trenes, boleteros, el resto del personal, equipos y comisión bancaria. El margen hoy es 31,9 %.
Para elegir usamos el costo total: operación más el costo del tiempo de espera, con un valor del tiempo de 3.000 pesos la hora. E4 cuesta 1,5 millones más al día en operación, pero ahorra 2,1 millones en espera: en total ahorra 0,59 millones diarios, unos 148 millones al año, y el margen sigue en 29,6 %.
E6a cuesta 3,5 millones más al día que E4: no se paga con tiempo, se justifica porque nadie queda abajo.
Y el margen resiste: solo se anula si el tren-km cuesta más de 13.100 pesos; supusimos 9.000.`);

// ---------------------------------------------------------------------------------------------------------
// 16 · Sensibilidad
// ---------------------------------------------------------------------------------------------------------
s = contenido("Resultados y mejoras", "¿Dependen las conclusiones de los supuestos?",
  "Movimos cada supuesto [S] a la vez y re-simulamos: el cuello de botella y E6a no cambian", "Sebastián");
imagen(s, "09_sensibilidad.png", M + 0.3, 1.72, 11.5, "Gráfico tornado: límite del tren y ahorro de E4 al mover cada supuesto");
const sens = [
  ["No cambian", "Cuello de botella (siempre el tren a Rancagua) y E6a con ×1,2, con todos los supuestos", VERDE],
  ["Importan", "Perfil de demanda (límite del tren 0,52–0,67), f (con 3 % gana E3) y valor del tiempo (E4 desde $2.170/h)", AZUL],
  ["No importan", "Validación ±50 %, torniquetes del Nos 4–8, puertas 4–8 y tarjeta bancaria 5–20 %", "8A97A8"],
];
sens.forEach(([t, d, c], i) => {
  const x = M + i * 4.1;
  tarjeta(s, x, 5.62, 3.93, 0.9, { color: BLANCO, borde: c });
  s.addText([{ text: t + ": ", options: { bold: true, color: c === "8A97A8" ? GRIS : c } }, { text: d, options: { color: OSCURO } }],
    { x: x + 0.15, y: 5.64, w: 3.65, h: 0.86, fontSize: 12.5, margin: 0, valign: "middle", isTextBox: true });
});
s.addNotes(`[Sebastián · 1,5 min]
Varios parámetros son supuestos nuestros, así que comprobamos si las conclusiones dependen de ellos. Movimos un supuesto a la vez, dos niveles cada uno, y re-simulamos seis escenarios con las dos demandas. El gráfico es un tornado: la línea oscura es el valor con los supuestos actuales y las barras muestran cuánto se mueve.
Lo que no cambia con ningún supuesto: el cuello de botella sigue siendo el tren a Rancagua, y con 20 % más de demanda la recomendación sigue siendo E6a.
Lo que sí importa: el perfil de la demanda, que mueve el límite del tren; la fracción que recarga, porque si fuera 3 % ya no hacen falta los boleteros extra y gana E3, que igual tiene la salida de 19:20; y el valor del tiempo: E4 conviene mientras valga al menos 2.170 pesos la hora.
Lo que no importa: tiempos de validación, torniquetes del Nos, puertas y tarjeta bancaria.
Por eso el dato que más conviene medir en terreno es cuántos pasajeros llegan por media hora.`);

// ---------------------------------------------------------------------------------------------------------
// 17 · Evidencia de cumplimiento
// ---------------------------------------------------------------------------------------------------------
pres.addSection({ title: "Cierre" });
s = contenido("Cierre", "Evidencia de cumplimiento",
  "Cada requisito del enunciado y de la rúbrica, con dónde se demuestra", "Renato");
const OK = { text: "✓", options: { bold: true, color: "3C6E0C", align: "center", fontSize: 15 } };
tabla(s, [["Requisito", "Evidencia", "Lámina", ""],
          ["Problema real y acotado", "Estación Alameda, punta tarde; datos [P], [A] y [O]", "2 · 6", OK],
          ["≥ 2 colas en serie · ≥ 1 cola con s ≥ 3", "Boletería → torniquetes → andén · torniquetes s = 10 y 6", "3", OK],
          ["No resoluble con fórmulas simples", "M/M/2 da ∞ en el peak; Schedule y capacidad por tren", "5", OK],
          ["Parámetros justificados (λ, μ, T, s)", "Origen de cada dato, cuenta de λ, calibración de f", "6 · 7 · 9", OK],
          ["Simulación correcta en CIW", "M/M/3 contra Erlang C: error ≤ 1 %, dentro del IC 95 %", "8", OK],
          ["W, L, Wq, Lq y ρ interpretados", "Caso base, 30 réplicas, IC 95 %; ley de Little", "10 · 11", OK],
          ["Pruebas de carga y límites máximos", "Demanda ×0,5 a ×2,0; el tren falla en ×0,62", "12", OK],
          ["Mejoras, re-simulación y comparación", "E1–E6b con ×1,0 y ×1,2, antes y después", "13 · 14", OK],
          ["Viabilidad económica", "Margen 31,9 % hoy y 29,6 % con E4; costo total", "15", OK],
          ["Justificación de supuestos", "Sensibilidad de 7 supuestos [S]", "16", OK],
          ["Repositorio y registro de prompts", "GitHub reproducible (un comando, semillas fijas) y registro de prompts", "18", OK]],
  M, 1.85, 12.13, [4.1, 6.08, 1.35, 0.6], { fontSize: 13.5, rowH: 0.395 });
s.addNotes(`[Renato · 1 min]
Para cerrar la parte técnica, esta lámina resume la evidencia de que cumplimos cada requisito del enunciado y de la rúbrica, y en qué lámina se demuestra.
El problema es real y acotado, con datos públicos, de la app de EFE y observados. Hay colas en serie y colas con 3 o más servidores. Mostramos que no se resuelve con fórmulas. Justificamos λ, μ, T y s, calibramos lo que no se puede observar y validamos CIW contra Erlang C. Obtuvimos e interpretamos W, L, Wq, Lq y ρ, hicimos pruebas de carga hasta encontrar los límites, propusimos mejoras, las re-simulamos y las comparamos, con su evaluación económica, y pusimos a prueba los supuestos.
Todo está en el repositorio de GitHub, que se reproduce con un solo comando, junto con el registro de prompts del trabajo con el agente.`);

// ---------------------------------------------------------------------------------------------------------
// 18 · Conclusiones y recomendación
// ---------------------------------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "UTEM_OSCURO", sectionTitle: "Cierre" });
s.addText("Conclusiones y recomendación", { placeholder: "title" });
expone(s, "Sebastián", true);
const conc = [
  ["Hoy: E4", "Abrir las 4 boleterías en punta y agregar una salida a las 19:20", [["21,0 → 11,6 min", "tiempo medio a Rancagua"], ["1.001 → 5", "pasajeros que quedan abajo"], ["−$0,59 M/día", "en costo total; margen 29,6 %"]], VERDE],
  ["Con +20 % de demanda: E6a", "Unidad doble en las salidas de 18:00, 19:20 y 20:15", [["0", "pasajeros abajo con ×1,2"], ["×1,39", "nuevo límite del tren"], ["+$3,54 M/día", "sobre E4: nivel de servicio"]], CELESTE],
];
conc.forEach(([t, d, datos, c], i) => {
  const x = M + i * 6.17;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.6, w: 5.96, h: 3.7, rectRadius: 0.1, fill: { color: "13325A" }, line: { color: "13325A" }, objectName: "Tarjeta" });
  s.addText([{ text: t, options: { bold: true, fontSize: 22, color: c, breakLine: true } }, { text: d, options: { fontSize: 15, color: BLANCO } }],
    { x: x + 0.3, y: 1.75, w: 5.4, h: 1.15, margin: 0, valign: "top", isTextBox: true });
  datos.forEach(([v, e], j) => {
    s.addText([{ text: v, options: { bold: true, fontSize: 24, color: BLANCO, breakLine: true } }, { text: e, options: { fontSize: 13, color: CELESTE } }],
      { x: x + 0.3, y: 2.75 + j * 0.85, w: 5.4, h: 0.8, margin: 0, valign: "middle", isTextBox: true });
  });
});
s.addText([{ text: "El cuello de botella es el itinerario, no la estación. ", options: { bold: true, color: BLANCO } },
           { text: "Las conclusiones resisten los supuestos; lo que más conviene medir es el perfil de demanda por media hora.", options: { color: CELESTE } }],
  { x: M, y: 5.65, w: 9.2, h: 0.75, fontSize: 15, margin: 0, valign: "middle", isTextBox: true });
s.addText("¿Preguntas?  ·  github.com/FiruKitsune/desempeno-trabajo-2-efe", { x: M, y: 6.6, w: 9.2, h: 0.4, fontSize: 14, bold: true, color: VERDE, margin: 0, isTextBox: true });
s.addImage({ path: LOGO_OSCURO, x: 11.75, y: 5.5, w: 0.95, h: 0.95 * 767 / 520, altText: "Logo UTEM" });
s.addNotes(`[Sebastián · 1,5 min]
Las conclusiones. Primero: el cuello de botella del sistema es el itinerario, no la estación. El hueco de 40 minutos en la hora peak deja a unas 1.000 personas sin subir a su primer tren.
Recomendación para hoy: E4, abrir las 4 boleterías en punta y agregar una salida a las 19:20. Baja el tiempo medio a Rancagua de 21 a 11,6 minutos, deja solo 5 pasajeros abajo, y es el escenario de menor costo total: ahorra 0,59 millones al día con un margen de 29,6 %.
Cuando la demanda crezca un 20 %, en unos dos años y medio al ritmo actual, recomendamos E6a: correr con unidad doble las salidas de 18:00, 19:20 y 20:15. Con eso nadie queda abajo y el límite sube a 1,39 veces la demanda actual. Cuesta 3,5 millones más al día: es una decisión de nivel de servicio.
Las conclusiones resisten los supuestos; lo que más conviene medir es la llegada de pasajeros por media hora.
Todo el código, los resultados y el registro de prompts están en el repositorio. Quedamos atentos a sus preguntas.`);

// ---------------------------------------------------------------------------------------------------------
(async () => {
  await pres.writeFile({ fileName: SALIDA });
  // Escribe los colores UTEM en el tema del archivo (paleta de PowerPoint al editar). Opcional: las formas ya
  // usan los colores HEX exactos, así que el archivo se ve igual aunque este paso no esté disponible.
  const tema = process.env.APLICAR_TEMA;
  if (tema && fs.existsSync(tema)) {
    const { applyTheme } = require(tema);
    await applyTheme(SALIDA, THEME);
    console.log("Tema UTEM aplicado");
  }
  console.log("Guardado", SALIDA);
})();
