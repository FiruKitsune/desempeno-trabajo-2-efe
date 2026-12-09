"""Gráficos para la presentación, con los colores institucionales UTEM (PNG en resultados/).

    01_red_colas.png            diagrama de la red de colas
    02_base_estaciones.png      caso base por estación (Wq y ρ)
    03_base_trenes.png          pasajeros por tren a Rancagua contra la capacidad
    04_prueba_carga.png         prueba de carga del caso base
    05_limites_escenarios.png   límite de demanda por componente y escenario
    06_comparacion_formulas.png fila de boletería: simulación vs M/M/2 bloque a bloque
    07_escenarios.png           comparación de escenarios (×1,0 y ×1,2)
    08_economia.png             costos incrementales y sensibilidad del margen
    09_sensibilidad.png         tornado: límite del tren y ahorro de E4 al mover cada supuesto [S]

Lee los CSV que generan caso_base.py, pruebas_carga.py, comparacion_formulas.py, escenarios.py, economia.py
y sensibilidad.py.
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")                     # sin ventana: solo archivos
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
from matplotlib.ticker import FuncFormatter, NullLocator

import escenarios as E
import parametros as P
import simulacion as S

AZUL, VERDE, OSCURO = "#004EAA", "#78BF26", "#0B2341"
GRIS, CELESTE, ROJO = "#8A97A8", "#9CC3EE", "#C8102E"
plt.rcParams.update({"font.size": 13, "axes.titlesize": 15, "axes.titleweight": "bold", "axes.labelsize": 13,
                     "axes.edgecolor": OSCURO, "axes.labelcolor": OSCURO, "xtick.color": OSCURO,
                     "ytick.color": OSCURO, "text.color": OSCURO, "axes.spines.top": False,
                     "axes.spines.right": False, "legend.frameon": False, "figure.dpi": 100,
                     "text.parse_math": False})   # los "$" de los montos no son fórmulas
NOMBRE_COMPONENTE = {"Boletería R": "Boletería Rancagua", "Torniquetes R": "Torniquetes Rancagua",
                     "Torniquetes N": "Torniquetes Nos"}
CORTO = {"Base": "actual", "E1": "4 boleterías", "E2": "Tarjeta\nbancaria", "E3": "Salida\n19:20",
         "E4": "E1 + E3", "E5": "E2 + E3", "E6a": "E4 +" + chr(10) + "unidad doble",
         "E6b": "E4 +" + chr(10) + "3 salidas"}


def coma(decimales=0):
    """Formato chileno en los ejes: coma decimal y punto de miles."""
    def f(x, _pos=None):
        texto = f"{x:,.{decimales}f}"
        return texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return FuncFormatter(f)


def num(x, decimales=1):
    return coma(decimales)(x)


def leer(nombre):
    with open(os.path.join(S.RESULTADOS, nombre), encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for fila in filas:
        for k, v in fila.items():
            if v == "infinito":
                fila[k] = float("inf")
                continue
            try:
                fila[k] = float(v)
            except (ValueError, TypeError):
                pass
    return filas


def guardar(fig, nombre):
    ruta = os.path.join(S.RESULTADOS, nombre)
    fig.savefig(ruta, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


# ---------------------------------------------------------------------------
def red_colas():
    fig, ax = plt.subplots(figsize=(15, 6.2))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    def caja(x, y, w, h, texto, color, texto_color="white", tam=12):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                                    fc=color, ec=OSCURO, lw=1.2))
        ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", color=texto_color, fontsize=tam,
                fontweight="bold", linespacing=1.3)

    def flecha(x0, y0, x1, y1, texto=None, dy=0.18):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=18, color=OSCURO, lw=1.6))
        if texto:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, texto, ha="center", va="bottom", fontsize=11)

    ax.text(0.1, 5.85, "Servicio Alameda–Rancagua", fontsize=14, fontweight="bold", color=AZUL)
    caja(0.1, 3.5, 2.0, 1.4, "Llegadas\nPoisson por\nbloques 30 min", GRIS)
    caja(3.3, 4.35, 2.4, 1.1, "[1] Boletería\ns = 2 (4 en E1)", VERDE, OSCURO)
    caja(6.6, 3.5, 2.4, 1.4, "[2] Torniquetes R\ns = 10", AZUL)
    caja(10.0, 3.5, 2.5, 1.4, "[3] Andén R\n6 puertas del\npróximo tren", AZUL)
    caja(13.2, 3.5, 1.7, 1.4, "Sale el\ntren\n(717 pax)", OSCURO)
    flecha(2.1, 4.6, 3.3, 4.9, f"f = {P.FRACCION_BOLETERIA:.0%}".replace(".", ","), dy=0.08)
    flecha(5.7, 4.9, 6.6, 4.5)
    flecha(2.1, 4.0, 6.6, 4.0, "1 − f (tarjeta EFE o bancaria)", dy=-0.55)
    flecha(9.0, 4.2, 10.0, 4.2)
    flecha(12.5, 4.2, 13.2, 4.2)
    ax.text(11.25, 3.1, "Ventana de puertas aleatoria por tren\n(2 vías, descenso y ventilación)",
            ha="center", va="top", fontsize=10.5, style="italic")

    ax.text(0.1, 2.35, "Tren Nos", fontsize=14, fontweight="bold", color=AZUL)
    caja(0.1, 0.3, 2.0, 1.4, "Llegadas\nPoisson por\nbloques 30 min", GRIS)
    caja(6.6, 0.3, 2.4, 1.4, "[4] Torniquetes N\ns = 6", AZUL)
    caja(10.0, 0.3, 2.5, 1.4, "[5] Andén N\n8 puertas,\n2 min c/6 min", AZUL)
    caja(13.2, 0.3, 1.7, 1.4, "Sale el\ntren\n(1.024 pax)", OSCURO)
    flecha(2.1, 1.0, 6.6, 1.0, "bip! / pase escolar")
    flecha(9.0, 1.0, 10.0, 1.0)
    flecha(12.5, 1.0, 13.2, 1.0)
    ax.set_title("Red de colas — Estación Alameda, punta tarde de un día hábil (17:30–20:30)", loc="left")
    return guardar(fig, "01_red_colas.png")


def base_estaciones():
    filas = leer("base_estaciones.csv")
    nombres = [f["estacion"].replace(" R", "\nRancagua").replace(" N", "\nNos") for f in filas]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 5.8))
    x = range(len(filas))
    a1.bar(x, [f["Wq"] for f in filas], yerr=[f["Wq_ic95"] for f in filas], color=AZUL, capsize=5,
           label="Wq medio")
    a1.scatter(x, [f["Wq_p95"] for f in filas], color=VERDE, s=90, zorder=3, marker="D", label="Wq percentil 95")
    for i, f in enumerate(filas):
        a1.text(i, f["Wq"] + f["Wq_ic95"] + 0.4, num(f["Wq"]), ha="center", fontsize=11, fontweight="bold")
    a1.set_xticks(list(x), nombres, fontsize=11)
    a1.set_ylabel("Espera en cola Wq (min)")
    a1.set_title("Espera por estación")
    a1.yaxis.set_major_formatter(coma(0))
    a1.legend(loc="upper left")

    ancho = 0.38
    a2.bar([i - ancho / 2 for i in x], [f["rho"] for f in filas], ancho, color=AZUL, label="ρ 17:30–20:30")
    a2.bar([i + ancho / 2 for i in x], [f["rho_peak"] for f in filas], ancho, color=VERDE, label="ρ hora peak")
    a2.axhline(0.95, color=ROJO, ls="--", lw=1.5)
    a2.text(2.0, 0.965, "ρ = 0,95", color=ROJO, ha="center", fontsize=11)
    for i, f in enumerate(filas):
        a2.text(i + ancho / 2, f["rho_peak"] + 0.02, num(f["rho_peak"], 2), ha="center", fontsize=10)
    a2.set_xticks(list(x), nombres, fontsize=11)
    a2.set_ylim(0, 1.1)
    a2.set_ylabel("Utilización ρ")
    a2.yaxis.set_major_formatter(coma(1))
    a2.set_title("Utilización por estación")
    a2.legend(loc="upper right", bbox_to_anchor=(1.0, 0.9))
    fig.suptitle("Caso base (30 réplicas): la boletería es la estación crítica (ρ peak ≈ 0,98)",
                 fontsize=16, fontweight="bold", color=OSCURO, x=0.01, ha="left")
    fig.tight_layout()
    return guardar(fig, "02_base_estaciones.png")


def base_trenes():
    filas = [f for f in leer("base_trenes_rancagua.csv") if f["salida"] not in ("17:05", "21:20")]
    fig, ax = plt.subplots(figsize=(14, 6))
    x = range(len(filas))
    ancho = 0.4
    quieren = [f["demanda"] for f in filas]
    suben = [f["suben"] for f in filas]
    ax.bar([i - ancho / 2 for i in x], quieren, ancho, color=AZUL, label="Quieren subir (primer tren que sale)",
           yerr=[f["demanda_ic95"] for f in filas], capsize=4)
    ax.bar([i + ancho / 2 for i in x], suben, ancho, color=VERDE,
           label="Suben (con capacidad; incluye a los que no cupieron en el tren anterior)")
    ax.axhline(P.CAPACIDAD_RANCAGUA, color=ROJO, ls="--", lw=2)
    ax.text(len(filas) - 0.5, P.CAPACIDAD_RANCAGUA + 25, "Capacidad 717", color=ROJO, ha="right", fontweight="bold")
    for i, f in enumerate(filas):
        ax.text(i - ancho / 2, quieren[i] + 35, num(quieren[i], 0), ha="center", fontsize=11)
        if f["exceso"] >= 1:
            ax.text(i - ancho / 2, quieren[i] + 110, f"+{num(f['exceso'], 0)}", ha="center", color=ROJO,
                    fontweight="bold", fontsize=12)
    ax.set_xticks(list(x), [f["salida"] for f in filas])
    ax.set_xlabel("Salida desde Alameda")
    ax.set_ylabel("Pasajeros por tren")
    ax.set_ylim(0, max(quieren) * 1.25)
    ax.yaxis.set_major_formatter(coma(0))
    ax.set_title("Caso base: el tren de 19:40 recibe ~1.200 pasajeros para 717 plazas (hueco de 40 min en el peak)",
                 loc="left", fontsize=14)
    ax.legend(loc="upper left")
    fig.tight_layout()
    return guardar(fig, "03_base_trenes.png")


def prueba_carga():
    detalle = sorted([f for f in leer("carga_detalle.csv") if f["escenario"] == "Base"],
                     key=lambda f: f["multiplicador"])
    trenes = [t for t in leer("carga_trenes.csv") if t["escenario"] == "Base"]
    m = [f["multiplicador"] for f in detalle]
    fig, ejes = plt.subplots(2, 2, figsize=(15, 10))
    (a1, a2), (a3, a4) = ejes

    a1.plot(m, [f["bol_Wq"] for f in detalle], "-o", color=VERDE, lw=2.5, label="Boletería")
    a1.plot(m, [f["tornR_Wq"] for f in detalle], "-s", color=AZUL, lw=2, label="Torniquetes Rancagua")
    a1.plot(m, [f["tornN_Wq"] for f in detalle], "-^", color=OSCURO, lw=2, label="Torniquetes Nos")
    a1.axhline(10, color=ROJO, ls="--")
    a1.text(m[0], 11, "umbral boletería: 10 min", color=ROJO, fontsize=11)
    a1.set_yscale("symlog", linthresh=1)
    a1.set_ylim(0, 100)
    a1.set_yticks([0, 0.5, 1, 2, 5, 10, 20, 50, 100])
    a1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v, 1 if v < 1 else 0)))
    a1.yaxis.set_minor_locator(NullLocator())
    a1.set_ylabel("Wq medio (min, escala log)")
    a1.set_title("Espera en cola")
    a1.legend(loc="center right")

    a2.plot(m, [f["bol_rho_peak"] for f in detalle], "-o", color=VERDE, lw=2.5, label="Boletería")
    a2.plot(m, [f["tornR_rho_peak"] for f in detalle], "-s", color=AZUL, lw=2, label="Torniquetes Rancagua")
    a2.plot(m, [f["tornN_rho_peak"] for f in detalle], "-^", color=OSCURO, lw=2, label="Torniquetes Nos")
    a2.axhline(0.95, color=ROJO, ls="--")
    a2.set_ylim(0, 1.3)
    a2.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    a2.set_ylabel("ρ en la hora peak")
    a2.yaxis.set_major_formatter(coma(1))
    a2.set_title("Utilización en la hora peak")
    a2.legend(loc="upper left", ncol=3, fontsize=10.5)

    a3.plot(m, [f["R_porc_abajo"] for f in detalle], "-o", color=AZUL, lw=2.5, label="Rancagua")
    a3.plot(m, [f["N_porc_abajo"] for f in detalle], "-^", color=OSCURO, lw=2, label="Nos")
    a3.axhline(1, color=ROJO, ls="--")
    a3.text(m[-1], 2.5, "umbral 1 %", color=ROJO, ha="right", fontsize=11)
    a3.set_ylabel("% pasajeros que no caben en su tren")
    a3.set_title("Pasajeros que quedan abajo")
    a3.legend(loc="upper left")

    for salida, color, marca in (("19:40", ROJO, "o"), ("18:00", AZUL, "s"), ("20:15", VERDE, "^")):
        serie = sorted([t for t in trenes if t["salida"] == salida], key=lambda t: t["multiplicador"])
        a4.plot([t["multiplicador"] for t in serie], [t["demanda"] for t in serie], "-" + marca, color=color,
                lw=2, label=f"Tren {salida}")
    a4.axhline(P.CAPACIDAD_RANCAGUA, color=OSCURO, ls="--")
    a4.text(m[0], P.CAPACIDAD_RANCAGUA + 40, "capacidad 717", fontsize=11)
    a4.set_ylabel("Pasajeros que quieren subir")
    a4.set_title("Trenes más cargados")
    a4.yaxis.set_major_formatter(coma(0))
    a4.legend(loc="upper left")

    for a in (a1, a2, a3, a4):
        a.set_xlabel("Multiplicador de la demanda actual")
        a.xaxis.set_major_formatter(coma(1))
        a.axvline(1.0, color=GRIS, lw=1, ls=":")
    fig.suptitle("Prueba de carga del caso base (10 réplicas por punto)", fontsize=17, fontweight="bold",
                 x=0.01, ha="left")
    fig.tight_layout()
    return guardar(fig, "04_prueba_carga.png")


def limites_escenarios():
    filas = leer("carga_limites.csv")
    componentes = ["Boletería R", "Torniquetes R", "Trenes Rancagua", "Torniquetes N", "Trenes Nos"]
    colores = [VERDE, AZUL, ROJO, OSCURO, GRIS]
    fig, ax = plt.subplots(figsize=(17, 6.3))
    ancho = 0.16
    for j, (c, color) in enumerate(zip(componentes, colores)):
        valores = [next(f for f in filas if f["escenario"] == e and f["componente"] == c) for e in E.ESCENARIOS]
        xs = [i + (j - 2) * ancho for i in range(len(E.ESCENARIOS))]
        ax.bar(xs, [v["limite_m"] for v in valores], ancho, color=color, label=NOMBRE_COMPONENTE.get(c, c))
        for xx, v in zip(xs, valores):
            ax.text(xx, v["limite_m"] + 0.03, v["limite"].replace("> ", ">").replace("< ", "<"),
                    ha="center", fontsize=9.5, rotation=90 if len(v["limite"]) > 3 else 0)
    ax.axhline(1.0, color=OSCURO, ls=":", lw=1.2)
    ax.axhline(1.2, color=ROJO, ls="--", lw=1.2)
    ax.text(-0.45, 1.23, "demanda ×1,2", color=ROJO, ha="left", fontsize=11)
    ax.set_xticks(range(len(E.ESCENARIOS)), [f"{e}\n{CORTO[e]}" for e in E.ESCENARIOS], fontsize=11)
    ax.set_ylabel("Límite de demanda (× la actual)")
    ax.set_ylim(0, 2.45)
    ax.yaxis.set_major_formatter(coma(1))
    ax.set_title("Límite de demanda por componente: el tren a Rancagua es lo primero que se satura", loc="left")
    ax.legend(ncol=5, loc="upper left", fontsize=11)
    fig.tight_layout()
    return guardar(fig, "05_limites_escenarios.png")


def comparacion_formulas():
    bloques = leer("comparacion_formulas_bloques.csv")
    fig, ax = plt.subplots(figsize=(14, 6))
    x = range(len(bloques))
    tope = 30
    mm2 = [min(b["Lq_MM2"], tope) for b in bloques]
    barras = ax.bar([i - 0.2 for i in x], mm2, 0.4, color=GRIS, label="Fórmula M/M/2 con el λ del bloque")
    for barra, b in zip(barras, bloques):
        if b["Lq_MM2"] > tope:                     # ρ > 1: la fórmula no tiene solución (fila infinita)
            barra.set_hatch("//")
            barra.set_edgecolor("white")
    ax.bar([i + 0.2 for i in x], [b["Lq_simulado"] for b in bloques], 0.4, color=AZUL,
           yerr=[b["Lq_simulado_ic95"] for b in bloques], capsize=4, label="Simulación CIW")
    for i, b in enumerate(bloques):
        etiqueta = "∞ (ρ > 1)" if b["Lq_MM2"] == float("inf") or b["Lq_MM2"] > tope else num(b["Lq_MM2"])
        ax.text(i - 0.2, mm2[i] + 0.5, etiqueta, ha="center", fontsize=10.5,
                color=ROJO if "∞" in etiqueta else OSCURO, fontweight="bold" if "∞" in etiqueta else "normal")
        ax.text(i + 0.2, b["Lq_simulado"] + b["Lq_simulado_ic95"] + 0.5, num(b["Lq_simulado"]), ha="center",
                fontsize=10.5)
        ax.text(i, -3.2, f"ρ = {num(b['rho_formula'], 2)}", ha="center", fontsize=10, color=OSCURO)
    ax.set_xticks(list(x), [b["bloque"] for b in bloques], fontsize=11)
    ax.set_ylim(-4, tope + 4)
    ax.set_ylabel("Personas en la fila de boletería (Lq)")
    ax.yaxis.set_major_formatter(coma(0))
    ax.set_title("Boletería: la fórmula estacionaria no sirve con demanda que cambia en el tiempo", loc="left")
    ax.legend(loc="upper left")
    fig.tight_layout()
    return guardar(fig, "06_comparacion_formulas.png")


def escenarios():
    filas = leer("escenarios_resumen.csv")
    fig, ejes = plt.subplots(1, 3, figsize=(18, 6.2))
    x = range(len(E.ESCENARIOS))
    ancho = 0.38
    for a, clave, titulo, dec in ((ejes[0], "R_total_medio", "Tiempo total hasta la salida del tren\n(Rancagua, min)", 1),
                                  (ejes[1], "R_quedan_abajo", "Pasajeros que no caben en su tren\n(Rancagua, por tarde)", 0),
                                  (ejes[2], "bol_Wq", "Espera en boletería Wq\n(min)", 1)):
        for k, (mult, color) in enumerate(((1.0, AZUL), (1.2, VERDE))):
            serie = [next(f for f in filas if f["escenario"] == e and f["multiplicador"] == mult) for e in E.ESCENARIOS]
            xs = [i + (k - 0.5) * ancho for i in x]
            a.bar(xs, [s[clave] for s in serie], ancho, color=color, yerr=[s[clave + "_ic95"] for s in serie],
                  capsize=3, label=f"demanda ×{num(mult)}")
            for xx, s in zip(xs, serie):
                a.text(xx, s[clave] + s[clave + "_ic95"], num(s[clave], dec), ha="center", va="bottom",
                       fontsize=9.5, rotation=90)
        a.set_xticks(list(x), E.ESCENARIOS, fontsize=11)
        a.set_title(titulo, fontsize=13.5)
        a.yaxis.set_major_formatter(coma(0))
        a.set_ylim(0, a.get_ylim()[1] * 1.18)
    ejes[0].legend(loc="upper right")
    fig.suptitle("Escenarios (30 réplicas): la salida de 19:20 (E3) baja el tiempo de todos; "
                 "E1/E2 eliminan la fila de boletería", fontsize=15, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.02, "E1: 4 boleterías · E2: tarjeta bancaria · E3: salida 19:20 · E4: E1+E3 · E5: E2+E3 · "
             "E6a: E4 + unidad doble 18:00, 19:20 y 20:15 · E6b: E4 + salidas 17:45, 19:10 y 20:00", fontsize=12)
    fig.tight_layout()
    return guardar(fig, "07_escenarios.png")


def economia():
    filas = leer("economia_escenarios.csv")
    sens = leer("economia_sensibilidad.csv")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(18, 6.6), gridspec_kw={"width_ratios": [1.45, 1]})
    otros = [e for e in E.ESCENARIOS if e != "Base"]
    ancho = 0.2
    for k, (mult, clave, color, etiqueta) in enumerate((
            (1.0, "delta_costo_operacion", GRIS, "Δ operación"),
            (1.0, "delta_costo_espera", VERDE, "Δ espera ×1,0"),
            (1.0, "delta_costo_total", AZUL, "Δ costo total ×1,0"),
            (1.2, "delta_costo_total", OSCURO, "Δ costo total ×1,2"))):
        serie = [next(f for f in filas if f["escenario"] == e and f["multiplicador"] == mult)[clave] / 1e6
                 for e in otros]
        xs = [i + (k - 1.5) * ancho for i in range(len(otros))]
        a1.bar(xs, serie, ancho, color=color, label=etiqueta)
        for xx, v in zip(xs, serie):
            a1.text(xx, v + (0.05 if v >= 0 else -0.05), num(v, 2), ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=9, rotation=90)
    a1.axhline(0, color=OSCURO, lw=1)
    a1.set_xticks(range(len(otros)), [f"{e}\n{CORTO[e]}" for e in otros], fontsize=11)
    a1.set_ylabel("Cambio vs caso base (millones $/día)")
    a1.yaxis.set_major_formatter(coma(1))
    a1.set_title("Costo incremental por escenario (negativo = ahorro)", fontsize=14)
    a1.legend(loc="lower left", fontsize=10.5, ncol=2)
    a1.set_ylim(a1.get_ylim()[0] * 1.35, a1.get_ylim()[1] * 1.35)

    costos = [int(k.split("_")[1]) for k in sens[0] if k.startswith("margen_")]
    for e, color, estilo in (("Base", OSCURO, "-"), ("E4", AZUL, "--"), ("E6a", GRIS, ":"), ("E6b", VERDE, "-.")):
        fila = next(s for s in sens if s["escenario"] == e)
        a2.plot(costos, [fila[f"margen_{c}"] / 1e6 for c in costos], estilo, color=color, lw=2.5,
                label=f"{e}: equilibrio ${num(fila['equilibrio_costo_tren_km'], 0)}/tren-km")
    a2.axhline(0, color=ROJO, lw=1.2)
    a2.axvline(P.COSTO_TREN_KM, color=GRIS, ls=":")
    a2.text(P.COSTO_TREN_KM + 150, a2.get_ylim()[1] * 0.92, "supuesto\n$9.000", fontsize=10.5)
    a2.set_xlabel("Costo por tren-km ($)")
    a2.set_ylabel("Margen diario (millones $)")
    a2.xaxis.set_major_formatter(coma(0))
    a2.yaxis.set_major_formatter(coma(0))
    a2.set_title("Sensibilidad del margen al costo por tren-km", fontsize=14)
    a2.legend(loc="lower left", fontsize=10.5)
    base = next(f for f in filas if f["escenario"] == "Base" and f["multiplicador"] == 1.0)
    fig.suptitle(f"Economía del día hábil: ingresos ${num(base['ingresos'] / 1e6)} M, margen base "
                 f"${num(base['margen'] / 1e6)} M ({num(base['margen_porc'], 0)} %)", fontsize=16,
                 fontweight="bold", x=0.01, ha="left")
    fig.tight_layout()
    return guardar(fig, "08_economia.png")


def sensibilidad():
    """Tornado: cuánto se mueven el límite del tren (hoy y con E4) y el ahorro de E4 al mover cada supuesto [S].

    Cada supuesto tiene dos barras finas (arriba el nivel bajo, abajo el alto) que parten del valor actual; si
    ningún nivel lo mueve más que `quieto`, se escribe "sin cambio" en gris.
    """
    if not os.path.exists(os.path.join(S.RESULTADOS, "sensibilidad_resumen.csv")):
        return "09_sensibilidad.png omitido: falta resultados/sensibilidad_resumen.csv (correr src/sensibilidad.py)"
    filas = leer("sensibilidad_resumen.csv")
    for f in filas:                                       # leer() convierte "4" en 4.0: se vuelve a texto
        if isinstance(f["nivel"], float):
            f["nivel"] = f"{f['nivel']:.0f}"
    ref, otros = filas[0], filas[1:]
    supuestos = list(dict.fromkeys(f["supuesto"] for f in otros))
    fig, ejes = plt.subplots(1, 3, figsize=(22, 7.6), gridspec_kw={"wspace": 0.55})
    paneles = (
        ("limite_tren_base_m", 1.0, 0.01, "Límite del tren a Rancagua, hoy" + chr(10) + "(× demanda actual)"),
        ("limite_tren_E4_m", 1.0, 0.01, "Límite del tren a Rancagua con E4" + chr(10) + "(× demanda actual)"),
        ("ahorro_E4_vs_base_x1", 1e6, 0.01, "Ahorro diario de E4 frente a hoy" + chr(10) + "(millones $/día, costo total)"),
    )
    for ax, (clave, escala, quieto, titulo) in zip(ejes, paneles):
        x_ref = ref[clave] / escala
        datos = []
        for s in supuestos:
            valores = [(f["nivel"], f[clave] / escala) for f in otros if f["supuesto"] == s]
            datos.append((s, valores, max(abs(v - x_ref) for _, v in valores)))
        datos.sort(key=lambda d: d[2])                     # el que más mueve queda arriba
        todos = [v for _, valores, _ in datos for _, v in valores] + [x_ref]
        ancho = max(max(todos) - min(todos), 0.1)
        for i, (s, valores, rango) in enumerate(datos):
            if rango < quieto:
                ax.text(x_ref + 0.03 * ancho, i, "sin cambio", va="center", fontsize=10.5, color=GRIS)
                continue
            for j, (nivel, v) in enumerate(valores):
                y = i + (0.19 if j == 0 else -0.19)
                ax.barh(y, v - x_ref, left=x_ref, height=0.34, color=(AZUL, VERDE)[j], alpha=0.9)
                chica = abs(v - x_ref) < 0.12 * ancho          # barra corta: etiqueta a la derecha de la línea
                derecha = v >= x_ref or chica
                x_texto = max(v, x_ref) if chica else v
                ax.text(x_texto + (0.02 if derecha else -0.02) * ancho, y, f"{nivel}: {num(v, 2)}", va="center",
                        ha="left" if derecha else "right", fontsize=10)
        ax.axvline(x_ref, color=OSCURO, lw=1.5)
        ax.set_yticks(range(len(datos)), [d[0] for d in datos], fontsize=11.5)
        ax.set_ylim(-0.6, len(datos) - 0.4)
        ax.set_xlim(min(todos) - 0.65 * ancho, max(todos) + 0.5 * ancho)
        ax.xaxis.set_major_formatter(coma(2))
        ax.set_title(titulo, fontsize=14)
        ax.set_xlabel(f"línea oscura = valor con los supuestos actuales ({num(x_ref, 2)})", fontsize=11)
        if clave.startswith("limite"):
            ax.text(0.02, 0.02, "límite: ≥ 1 % de los pasajeros" + chr(10) + "queda abajo (interpolado)",
                    transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5, color=GRIS)
        else:
            ax.axvline(0, color=ROJO, ls=":", lw=1.5)
            ax.text(-0.03 * ancho, 0, "bajo 0: hoy" + chr(10) + "cuesta menos que E4", color=ROJO,
                    ha="right", va="center", fontsize=10)
    fig.legend(handles=[Patch(color=AZUL, label="nivel bajo (perfil: más plano)"),
                        Patch(color=VERDE, label="nivel alto (perfil: más marcado)")],
               loc="upper right", ncol=2, fontsize=11.5, frameon=False, bbox_to_anchor=(0.99, 1.0))
    fig.suptitle("Sensibilidad: se mueve un supuesto [S] a la vez", fontsize=16, fontweight="bold",
                 x=0.01, ha="left")
    fig.subplots_adjust(top=0.83, left=0.09, right=0.98, bottom=0.12)
    return guardar(fig, "09_sensibilidad.png")


def main():
    for funcion in (red_colas, base_estaciones, base_trenes, prueba_carga, limites_escenarios,
                    comparacion_formulas, escenarios, economia, sensibilidad):
        print("Guardado", funcion())


if __name__ == "__main__":
    main()
