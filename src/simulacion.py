"""Corre réplicas del modelo y calcula los indicadores de colas (PLAN.md, sección 5.2).

Por réplica, y luego promediado sobre N réplicas con intervalo de confianza del 95 % (t de Student):

  Por estación (nodo):   λ efectiva, W, Wq (media y percentil 95), L, Lq y ρ, en la ventana medida
                         (17:30–20:30) y en la hora peak (18:30–19:30).
  Por clase de pasajero: W y Wq por estación, tiempo en la red y TIEMPO TOTAL hasta la salida del tren.
  Por tren:              pasajeros que quieren subir comparados con la capacidad, cuántos suben y
                         cuántos quedan abajo y toman el tren siguiente.

Definiciones usadas:
  - Pasajeros medidos: los que entran a la estación entre 17:30 y 20:30. W y Wq se calculan sobre ellos.
  - L y Lq: promedios en el tiempo (integral de la cantidad en el nodo / largo del intervalo), contando
    a todos los presentes en el intervalo, incluidos los que llegaron durante el calentamiento.
  - ρ: tiempo ocupado de los servidores / tiempo-servidor disponible. En los andenes, el disponible es
    puertas × tiempo con puertas abiertas (un andén sin tren no tiene servidores).
  - Andén: el Wq del andén es la espera hasta que se abren las puertas del próximo tren y hay una
    puerta libre. CIW no conoce la capacidad del tren: si el tren está lleno, igual registra la subida.
    La asignación a trenes (asignar_trenes) aplica la capacidad y manda a los que no caben al tren
    siguiente. Por eso el TIEMPO TOTAL se calcula con la asignación, no con el registro de CIW.
"""
import atexit
import csv
import math
import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import ciw
import numpy as np

import modelo
import parametros as P

RESULTADOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resultados")

# Nodo de entrada a la red y nodo de andén de cada clase.
ANDEN_DE_CLASE = {"Recarga": 3, "TarjetaEFE": 3, "Bancaria": 3, "Nos": 5}
SERVICIO_DE_CLASE = {"Recarga": "Rancagua", "TarjetaEFE": "Rancagua", "Bancaria": "Rancagua", "Nos": "Nos"}


# ---------------------------------------------------------------------------
# Estadística
# ---------------------------------------------------------------------------
# Cuantiles t de Student de dos colas al 95 % (t_{0,975; gl}). Para gl > 120 se usa 1,96.
_T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
         10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110,
         18: 2.101, 19: 2.093, 20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060,
         26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042, 40: 2.021, 60: 2.000, 120: 1.980}


def t975(gl):
    """Cuantil 0,975 de la t de Student; interpola linealmente entre los valores de la tabla."""
    if gl in _T975:
        return _T975[gl]
    if gl > 120:
        return 1.960
    claves = sorted(_T975)
    for a, b in zip(claves, claves[1:]):
        if a < gl < b:
            return _T975[a] + (_T975[b] - _T975[a]) * (gl - a) / (b - a)
    return 1.960


def media_ic(valores):
    """Media y semiancho del IC 95 % de una lista de valores por réplica (ignora None/NaN)."""
    x = [v for v in valores if v is not None and not (isinstance(v, float) and math.isnan(v))]
    if not x:
        return float("nan"), float("nan")
    if len(x) == 1:
        return x[0], float("nan")
    m = float(np.mean(x))
    return m, t975(len(x) - 1) * float(np.std(x, ddof=1)) / math.sqrt(len(x))


def _media(x):
    return float(np.mean(x)) if len(x) else float("nan")


def _p95(x):
    return float(np.percentile(x, 95)) if len(x) else float("nan")


def promedio_temporal(inicios, fines, a, b):
    """Promedio en [a, b] de cuántos intervalos [inicio, fin) están activos (L o Lq de un nodo)."""
    if len(inicios) == 0:
        return 0.0
    solape = np.clip(np.minimum(fines, b) - np.maximum(inicios, a), 0.0, None)
    return float(solape.sum() / (b - a))


def servidor_minutos(servidores, a, b):
    """Tiempo-servidor disponible en [a, b]: s × (b − a) si s es fijo; integra el Schedule si no."""
    if isinstance(servidores, int):
        return servidores * (b - a)
    total, inicio = 0.0, 0.0
    for n, fin in zip(servidores.numbers_of_servers, servidores.shift_end_dates):
        total += n * max(0.0, min(fin, b) - max(inicio, a))
        inicio = fin
    return total


# ---------------------------------------------------------------------------
# Asignación de pasajeros a trenes
# ---------------------------------------------------------------------------
def asignar_trenes(llegadas_anden, trenes):
    """Asigna cada pasajero a un tren según la regla observada y la capacidad.

    llegadas_anden: lista de (hora en que el pasajero entra al andén, id), de los registros del andén.
    Regla: el pasajero toma el PRIMER tren que sale después de que entra al andén (si hay dos abiertos,
    sube al que sale primero; si solo está abierto uno que sale después, espera al que sale antes).
    Si ese tren ya está lleno (capacidad), se queda en el andén y sube al siguiente con espacio.

    Se asigna por la hora de entrada al andén y no por la hora en que CIW registra la subida: si un tren
    llega muy atrasado, su ventana puede durar ~1–3 min y las puertas no alcanzan a subir a todos antes
    de la hora de salida. En la realidad el tren espera a que suba la gente que está en el andén (la
    salida se atrasa un poco); el modelo mantiene la hora de salida y no deja a esos pasajeros abajo.

    Devuelve:
      tren_de:  id del pasajero → índice del tren en que viaja (None si no alcanza ningún tren)
      demanda:  por tren, cuántos quisieron subir según la regla (sin límite de capacidad)
      suben:    por tren, cuántos subieron (con límite de capacidad)
      quedaron: ids de los pasajeros que no cupieron en su primer tren y tuvieron que esperar otro
    """
    orden = sorted(range(len(trenes)), key=lambda i: trenes[i]["salida"])
    restante = [t["capacidad"] for t in trenes]
    demanda = [0] * len(trenes)
    suben = [0] * len(trenes)
    tren_de = {}
    quedaron = set()
    for llega, pid in sorted(llegadas_anden):
        futuros = [i for i in orden if trenes[i]["salida"] > llega]
        if not futuros:
            tren_de[pid] = None
            continue
        demanda[futuros[0]] += 1                          # el que sale primero (sin mirar capacidad)
        con_espacio = [i for i in futuros if restante[i] > 0]
        if not con_espacio:
            tren_de[pid] = None
            quedaron.add(pid)
            continue
        j = con_espacio[0]                                # el primero con espacio
        if j != futuros[0]:
            quedaron.add(pid)                             # se quedó abajo del tren que quería
        restante[j] -= 1
        suben[j] += 1
        tren_de[pid] = j
    return tren_de, demanda, suben, quedaron


# ---------------------------------------------------------------------------
# Una réplica
# ---------------------------------------------------------------------------
def replica(config, r):
    """Simula la réplica r y devuelve sus indicadores (diccionarios de números, sin promediar)."""
    red, trenes_r, trenes_n = modelo.preparar_replica(config, r)
    sim = ciw.Simulation(red)
    sim.simulate_until_max_time(P.FIN_SIMULACION)
    registros = sim.get_all_records()
    pendientes = sum(len(n.all_individuals) for n in sim.transitive_nodes)

    a, b = P.VENTANA_MEDICION
    pa, pb = P.HORA_PEAK

    # Primera llegada de cada pasajero a la estación (define si se mide) y su clase.
    entrada, clase_de = {}, {}
    for reg in registros:
        if reg.id_number not in entrada or reg.arrival_date < entrada[reg.id_number]:
            entrada[reg.id_number] = reg.arrival_date
        clase_de[reg.id_number] = reg.customer_class
    medido = {pid for pid, t in entrada.items() if a <= t < b}

    por_nodo = defaultdict(list)
    for reg in registros:
        por_nodo[reg.node].append(reg)

    # --- Indicadores por estación ---
    nodos = {}
    for n, nombre in enumerate(modelo.NODOS, start=1):
        regs = por_nodo.get(n, [])
        llegada = np.array([x.arrival_date for x in regs])
        inicio = np.array([x.service_start_date for x in regs])
        fin_serv = np.array([x.service_end_date for x in regs])
        salida = np.array([x.exit_date for x in regs])
        med = [x for x in regs if x.id_number in medido]
        wq = np.array([x.waiting_time for x in med])
        w = np.array([x.exit_date - x.arrival_date for x in med])
        wq_peak = np.array([x.waiting_time for x in med if pa <= x.arrival_date < pb])
        servidores = red.service_centres[n - 1].number_of_servers
        fila = {
            "lambda": float(((llegada >= a) & (llegada < b)).sum() / (b - a)) if len(regs) else 0.0,
            "lambda_peak": float(((llegada >= pa) & (llegada < pb)).sum() / (pb - pa)) if len(regs) else 0.0,
            "W": _media(w), "Wq": _media(wq), "Wq_p95": _p95(wq), "Wq_peak": _media(wq_peak),
            "L": promedio_temporal(llegada, salida, a, b),
            "Lq": promedio_temporal(llegada, inicio, a, b),
            "L_peak": promedio_temporal(llegada, salida, pa, pb),
            "Lq_peak": promedio_temporal(llegada, inicio, pa, pb),
        }
        for sufijo, (u, v) in (("", (a, b)), ("_peak", (pa, pb))):
            disponible = servidor_minutos(servidores, u, v)
            ocupado = promedio_temporal(inicio, fin_serv, u, v) * (v - u)
            fila["rho" + sufijo] = ocupado / disponible if disponible > 0 else float("nan")
        # Lq por bloque de 30 min (17:00–20:30), para comparar con fórmulas bloque a bloque.
        fila["Lq_bloques"] = [promedio_temporal(llegada, inicio, u, u + 30.0)
                              for u in [0.0] + P.BLOQUES_FIN[:-1]]
        nodos[nombre] = fila

    # --- Asignación a trenes y tiempo total hasta la salida ---
    trenes_res = {}
    tren_de = {}
    quedaron = set()
    for servicio, nodo_anden, trenes in (("Rancagua", 3, trenes_r), ("Nos", 5, trenes_n)):
        llegadas_anden = [(x.arrival_date, x.id_number) for x in por_nodo.get(nodo_anden, [])]
        asignacion, demanda, suben, abajo = asignar_trenes(llegadas_anden, trenes)
        quedaron |= abajo
        tren_de.update({pid: (servicio, k) for pid, k in asignacion.items()})
        trenes_res[servicio] = [{"salida": t["salida"], "abre": t["abre"], "en_anden": t["en_anden"],
                                 "capacidad": t["capacidad"], "demanda": demanda[k], "suben": suben[k]}
                                for k, t in enumerate(trenes)]
    sin_tren = sum(1 for pid in medido if tren_de.get(pid, (None, None))[1] is None)

    # --- Por clase ---
    clases = {}
    for clase in modelo.CLASES:
        ids = [pid for pid in medido if clase_de[pid] == clase]
        fila = {"n": len(ids)}
        for n, nombre in enumerate(modelo.NODOS, start=1):
            med = [x for x in por_nodo.get(n, []) if x.id_number in medido and x.customer_class == clase]
            if med:
                fila[f"{nombre}|Wq"] = _media([x.waiting_time for x in med])
                fila[f"{nombre}|Wq_p95"] = _p95([x.waiting_time for x in med])
                fila[f"{nombre}|W"] = _media([x.exit_date - x.arrival_date for x in med])
        # Tiempo en la red: de la entrada hasta que llega a la puerta del tren y sube (registro CIW).
        nodo_anden = ANDEN_DE_CLASE[clase]
        fin_red = {x.id_number: x.exit_date for x in por_nodo.get(nodo_anden, [])}
        en_red = [fin_red[pid] - entrada[pid] for pid in ids if pid in fin_red]
        # Tiempo total: de la entrada hasta que SALE su tren (con capacidad aplicada).
        total = []
        for pid in ids:
            servicio, k = tren_de.get(pid, (None, None))
            if k is not None:
                trenes = trenes_res[servicio]
                total.append(trenes[k]["salida"] - entrada[pid])
        fila.update({"en_red": _media(en_red), "total": _media(total), "total_p95": _p95(total)})
        clases[clase] = fila

    # --- Por servicio: pasajeros medidos, cuántos quedan abajo y horas-pasajero hasta la salida ---
    servicios = {}
    for servicio in ("Rancagua", "Nos"):
        ids = [pid for pid in medido if SERVICIO_DE_CLASE[clase_de[pid]] == servicio]
        abajo = sum(1 for pid in ids if pid in quedaron)
        totales = [trenes_res[servicio][tren_de[pid][1]]["salida"] - entrada[pid]
                   for pid in ids if tren_de.get(pid, (None, None))[1] is not None]
        servicios[servicio] = {"n": len(ids), "quedan_abajo": abajo,
                               "porc_abajo": 100.0 * abajo / len(ids) if ids else 0.0,
                               "horas_pasajero": float(np.sum(totales)) / 60.0,
                               "total_medio": _media(totales), "total_p95": _p95(totales)}

    return {"nodos": nodos, "clases": clases, "trenes": trenes_res, "servicios": servicios,
            "sin_tren": sin_tren, "pendientes": pendientes}


# ---------------------------------------------------------------------------
# N réplicas y tablas
# ---------------------------------------------------------------------------
# Réplicas en paralelo: cada réplica tiene su semilla fija, así que el resultado es el mismo que en
# serie (solo cambia el tiempo). SIM_PROCESOS=1 obliga a correr en serie.
PROCESOS = int(os.environ.get("SIM_PROCESOS", max(1, (os.cpu_count() or 2) - 1)))
_pool = None


def _obtener_pool():
    """Crea una sola vez el grupo de procesos y lo reutiliza (crearlo cuesta ~1–2 s en Windows)."""
    global _pool
    if _pool is None:
        _pool = ProcessPoolExecutor(max_workers=PROCESOS)
        atexit.register(_pool.shutdown)
    return _pool


def correr(config, n_replicas=P.N_REPLICAS, mostrar_avance=False):
    """Corre n réplicas (semillas fijas) y devuelve la lista de resultados por réplica, en orden."""
    if PROCESOS > 1 and n_replicas > 1:
        return list(_obtener_pool().map(replica, [config] * n_replicas, range(n_replicas)))
    resultados = []
    for r in range(n_replicas):
        resultados.append(replica(config, r))
        if mostrar_avance:
            print(f"  réplica {r + 1}/{n_replicas}", end="\r", flush=True)
    if mostrar_avance:
        print()
    return resultados


def correr_lote(trabajos, n_replicas):
    """Corre varias configuraciones de una vez (todas sus réplicas mezcladas en el grupo de procesos).

    trabajos: dict nombre → config. Devuelve dict nombre → lista de resultados por réplica.
    Es más rápido que llamar a correr() una por una porque no deja procesos ociosos entre configuraciones.
    """
    tareas = [(nombre, r) for nombre in trabajos for r in range(n_replicas)]
    configs = [trabajos[nombre] for nombre, _ in tareas]
    reps = [r for _, r in tareas]
    if PROCESOS > 1:
        salida = list(_obtener_pool().map(replica, configs, reps, chunksize=2))
    else:
        salida = [replica(c, r) for c, r in zip(configs, reps)]
    resultados = {nombre: [] for nombre in trabajos}
    for (nombre, _), res in zip(tareas, salida):
        resultados[nombre].append(res)
    return resultados


METRICAS_NODO = ["lambda", "lambda_peak", "W", "Wq", "Wq_p95", "Wq_peak", "L", "Lq",
                 "L_peak", "Lq_peak", "rho", "rho_peak"]


def tabla_nodos(resultados):
    """Una fila por estación: media e IC 95 % de cada indicador."""
    filas = []
    for nombre in modelo.NODOS:
        fila = {"estacion": nombre}
        for m in METRICAS_NODO:
            media, ic = media_ic([res["nodos"][nombre][m] for res in resultados])
            fila[m], fila[m + "_ic95"] = media, ic
        filas.append(fila)
    return filas


def tabla_clases(resultados):
    """Una fila por clase y estación que visita, más el tiempo en la red y el tiempo total."""
    filas = []
    for clase in modelo.CLASES:
        claves = sorted({k for res in resultados for k in res["clases"][clase] if "|" in k})
        estaciones = [e for e in modelo.NODOS if any(k.startswith(e + "|") for k in claves)]
        for estacion in estaciones:
            fila = {"clase": clase, "estacion": estacion}
            for m in ("W", "Wq", "Wq_p95"):
                media, ic = media_ic([res["clases"][clase].get(f"{estacion}|{m}") for res in resultados])
                fila[m], fila[m + "_ic95"] = media, ic
            filas.append(fila)
    return filas


def tabla_tiempo_total(resultados):
    """Una fila por clase: pasajeros medidos, tiempo en la red y tiempo total hasta la salida del tren."""
    filas = []
    for clase in modelo.CLASES:
        fila = {"clase": clase, "servicio": SERVICIO_DE_CLASE[clase]}
        for m in ("n", "en_red", "total", "total_p95"):
            media, ic = media_ic([res["clases"][clase][m] for res in resultados])
            fila[m], fila[m + "_ic95"] = media, ic
        filas.append(fila)
    return filas


def tabla_trenes(resultados, servicio):
    """Una fila por tren: demanda (quienes quieren subir) vs capacidad, y cuántos suben de verdad."""
    filas = []
    n_trenes = len(resultados[0]["trenes"][servicio])
    for k in range(n_trenes):
        datos = [res["trenes"][servicio][k] for res in resultados]
        t0 = datos[0]
        demanda = [d["demanda"] for d in datos]
        suben = [d["suben"] for d in datos]
        exceso = [max(0, d["demanda"] - d["capacidad"]) for d in datos]
        ventana = [d["salida"] - d["abre"] for d in datos]
        fila = {"servicio": servicio, "salida": P.a_hhmm(t0["salida"]), "capacidad": t0["capacidad"]}
        for nombre, valores in (("demanda", demanda), ("suben", suben), ("exceso", exceso),
                                ("ventana_min", ventana)):
            media, ic = media_ic(valores)
            fila[nombre], fila[nombre + "_ic95"] = media, ic
        fila["demanda_max"] = max(demanda)
        fila["porc_replicas_sobre_capacidad"] = 100.0 * sum(e > 0 for e in exceso) / len(exceso)
        fila["ocupacion_porc"] = 100.0 * fila["suben"] / t0["capacidad"]
        filas.append(fila)
    return filas


def guardar_csv(filas, nombre):
    """Guarda una tabla (lista de diccionarios) en resultados/<nombre>, con números redondeados."""
    os.makedirs(RESULTADOS, exist_ok=True)
    ruta = os.path.join(RESULTADOS, nombre)
    columnas = list(filas[0].keys())
    for fila in filas[1:]:
        columnas += [c for c in fila if c not in columnas]
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=columnas)
        escritor.writeheader()
        for fila in filas:
            escritor.writerow({k: _celda(v) for k, v in fila.items()})
    return ruta


def _celda(v):
    """Valor de una celda del CSV, en español: sí/no, «infinito» y vacío en vez de True/False, inf y nan."""
    if isinstance(v, bool):
        return "sí" if v else "no"
    if isinstance(v, float):
        if math.isinf(v):
            return "infinito" if v > 0 else "-infinito"
        if math.isnan(v):
            return ""
        return round(v, 4)
    if v is None:
        return ""
    return v
