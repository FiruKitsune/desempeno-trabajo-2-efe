"""Sensibilidad de las conclusiones a los supuestos [S] (PLAN.md, sección 7.4).

Se mueve UN supuesto a la vez, dejando todo lo demás en su valor actual (parametros.py):

    Supuesto                              Actual          Niveles probados
    Fracción con tarjeta bancaria g       10 %            5 % y 20 %
    Tiempos de validación en torniquete   1–5 s / 2–7 s   −50 % y +50 % (los tres medios de pago)
    Torniquetes del Tren Nos              6               4 y 8
    Puertas por tren a Rancagua           6               4 y 8 (por unidad; la unidad doble de E6a tiene el doble)
    Perfil de demanda (pesos por bloque)  peak 1,29 × media  más plano (1,11 ×) y más marcado (1,57 ×), misma demanda total
    Fracción que recarga f                4,0 % (calibrada)  3 % y 5 %
    Valor del tiempo                      $3.000/h        $2.000 y $5.000/h (solo cambia la economía)

Para cada nivel se simulan (con números aleatorios comunes, igual que en escenarios.py):
  - Base, E3, E4, E5, E6a y E6b con demanda ×1,0 y ×1,2, 30 réplicas. E1 y E2 quedan fuera porque no tocan el
    itinerario y en el caso actual cuestan casi lo mismo que la base (nunca compiten por el primer lugar).
  - Límite del tren a Rancagua del caso base (m = 0,4 … 0,9) y de E4 (m = 0,8 … 1,5), 10 réplicas por punto,
    con el mismo criterio que pruebas_carga.py (≥ 1 % de los pasajeros queda abajo, interpolado).

Y se informa si cambia:
  1. el cuello de botella principal: el componente con mayor índice de saturación = indicador / umbral de
     pruebas_carga.py (trenes: % abajo / 1 %; boletería: máx(Wq / 10 min, Lq peak / 20); torniquetes:
     máx(Wq / 0,5 min, ρ peak / 0,95)). Se mira en la base con ×1,0 y en E4 con ×1,2;
  2. el límite de carga del tren a Rancagua (se considera que cambia si se mueve más de 0,05 veces la demanda);
  3. el ranking de escenarios por costo total (operación + espera), con ×1,0 y con ×1,2;
  4. la recomendación, con la misma regla del README:
       hoy       = el escenario de menor costo total con la demanda actual (hoy: E4);
       con ×1,2  = entre los que dejan abajo menos del 1 % con ×1,2, el de menor costo de operación (hoy: E6a).

Además, para el valor del tiempo se calcula el rango exacto en que E4 sigue siendo el de menor costo total
(el costo total es lineal en el valor del tiempo, así que basta con barrerlo).

Uso:  python src/sensibilidad.py  → resultados/sensibilidad_resumen.csv, sensibilidad_detalle.csv,
                                    sensibilidad_limite.csv, sensibilidad_valor_tiempo.csv
"""
import json
import os
import shutil
import time

import economia as EC
import escenarios as E
import parametros as P
import pruebas_carga as PC
import simulacion as S

ESCENARIOS_SENS = ["Base", "E3", "E4", "E5", "E6a", "E6b"]
MULTIPLICADORES = [1.0, 1.2]
GRILLA_LIMITE = {"Base": [0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                 "E4": [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5]}
REPLICAS_LIMITE = PC.REPLICAS_CARGA
TOLERANCIA_LIMITE = 0.05

# Punto de control: los resultados de cada variante se guardan apenas terminan, así una corrida cortada (el equipo
# se apagó una vez por la carga de CPU) sigue desde donde quedó. La carpeta se borra al terminar bien.
CARPETA_CONTROL = os.path.join(os.path.dirname(S.RESULTADOS), ".control_sensibilidad")

# Perfiles alternativos de demanda (pesos de 17:00, 17:30, …, 20:00). Los pesos medidos (sin el bloque de
# calentamiento) suman 6,5 igual que el actual, así que la demanda total de la punta es la misma; cambia la
# altura del peak 18:30–19:30 respecto de la media: actual 1,4 / 1,083 = 1,29.
PESOS_PLANO = [0.85, 0.95, 1.05, 1.20, 1.20, 1.15, 0.95]     # peak 1,11 × la media
PESOS_MARCADO = [0.55, 0.75, 1.00, 1.70, 1.70, 0.85, 0.50]   # peak 1,57 × la media

# (supuesto, nivel, cambios). "ref" son los valores actuales de parametros.py.
VARIANTES = [
    ("ref", "Valores actuales", "actual", {}),
    ("g", "Tarjeta bancaria g", "5 %", {"g": 0.05}),
    ("g", "Tarjeta bancaria g", "20 %", {"g": 0.20}),
    ("validacion", "Validación en torniquete", "−50 %", {"factor_validacion": 0.5}),
    ("validacion", "Validación en torniquete", "+50 %", {"factor_validacion": 1.5}),
    ("torniquetes_nos", "Torniquetes Nos", "4", {"torniquetes_nos": 4}),
    ("torniquetes_nos", "Torniquetes Nos", "8", {"torniquetes_nos": 8}),
    ("puertas", "Puertas por tren Rancagua", "4", {"puertas_rancagua": 4}),
    ("puertas", "Puertas por tren Rancagua", "8", {"puertas_rancagua": 8}),
    ("perfil", "Perfil de demanda", "más plano", {"pesos": PESOS_PLANO}),
    ("perfil", "Perfil de demanda", "más marcado", {"pesos": PESOS_MARCADO}),
    ("f", "Fracción que recarga f", "3 %", {"f": 0.03}),
    ("f", "Fracción que recarga f", "5 %", {"f": 0.05}),
    ("valor_tiempo", "Valor del tiempo", "$2.000/h", {"valor_tiempo": 2_000}),
    ("valor_tiempo", "Valor del tiempo", "$5.000/h", {"valor_tiempo": 5_000}),
]
SOLO_ECONOMIA = {"valor_tiempo"}


def clave(variante):
    return f"{variante[0]}|{variante[2]}"


def config_variante(escenario, multiplicador, cambios):
    """Configuración del escenario con un supuesto movido. Sin cambios es idéntica a escenarios.py."""
    c = E.config_escenario(escenario, multiplicador)
    campana = E.CAMBIOS[escenario].get("bancaria", False)
    if "f" in cambios:                     # con la campaña (E2, E5) la mitad de quienes recargan deja de hacerlo
        c["fraccion_boleteria"] = cambios["f"] / 2 if campana else cambios["f"]
    if "g" in cambios and not campana:     # con la campaña la meta del 25 % no cambia
        c["fraccion_bancaria"] = cambios["g"]
    for k in ("factor_validacion", "torniquetes_nos", "puertas_rancagua"):
        if k in cambios:
            c[k] = cambios[k]
    if "pesos" in cambios:
        c["lambda_rancagua"] = P.tasas_por_bloque(P.PAX_PUNTA_RANCAGUA, cambios["pesos"])
        c["lambda_nos"] = P.tasas_por_bloque(P.PAX_PUNTA_NOS, cambios["pesos"])
    return c


def variante_simulada(variante):
    """La variante cuyos resultados de simulación se usan (las de solo economía usan la de referencia)."""
    return VARIANTES[0] if variante[0] in SOLO_ECONOMIA else variante


# ---------------------------------------------------------------------------
# Indicadores derivados
# ---------------------------------------------------------------------------
def indices_saturacion(fila):
    """Índice de saturación de cada componente = indicador / umbral de pruebas_carga.py (≥ 1 = falla)."""
    return {
        "Trenes Rancagua": fila["R_porc_abajo"] / PC.UMBRAL_PCT_ABAJO,
        "Boletería R": max(fila["bol_Wq"] / PC.UMBRAL_WQ_BOLETERIA, fila["bol_Lq_peak"] / PC.UMBRAL_LQ_BOLETERIA),
        "Torniquetes R": max(fila["tornR_Wq"] / PC.UMBRAL_WQ_TORNIQUETE, fila["tornR_rho_peak"] / PC.UMBRAL_RHO),
        "Torniquetes N": max(fila["tornN_Wq"] / PC.UMBRAL_WQ_TORNIQUETE, fila["tornN_rho_peak"] / PC.UMBRAL_RHO),
        "Trenes Nos": fila["N_porc_abajo"] / PC.UMBRAL_PCT_ABAJO,
    }


def cuello(fila):
    """(componente principal, su índice, segundo componente, su índice)."""
    orden = sorted(indices_saturacion(fila).items(), key=lambda x: -x[1])
    return orden[0][0], orden[0][1], orden[1][0], orden[1][1]


def limite_tren(filas):
    """Multiplicador en que el tren a Rancagua deja abajo al 1 % (interpolado). Devuelve (valor, texto)."""
    filas = sorted(filas, key=lambda f: f["multiplicador"])
    anterior = None
    for f in filas:
        if f["R_porc_abajo"] >= PC.UMBRAL_PCT_ABAJO:
            if anterior is None:
                return None, f"< {f['multiplicador']:.1f}".replace(".", ",")
            ya, yb = anterior["R_porc_abajo"], f["R_porc_abajo"]
            m = anterior["multiplicador"] + (PC.UMBRAL_PCT_ABAJO - ya) * (f["multiplicador"] - anterior["multiplicador"]) / (yb - ya)
            return m, f"{m:.2f}".replace(".", ",")
        anterior = f
    return None, f"> {filas[-1]['multiplicador']:.1f}".replace(".", ",")


def costos(escenario, multiplicador, fila, cambios):
    """Costo de operación, de espera y total ($/día) de un escenario bajo una variante."""
    g = cambios.get("g", P.FRACCION_BANCARIA)
    valor_tiempo = cambios.get("valor_tiempo", P.VALOR_TIEMPO_HORA)
    operacion = EC.costos_operacion(escenario, multiplicador, fraccion_bancaria=g)["costo_operacion"]
    espera = fila["R_horas_pasajero"] * valor_tiempo
    return operacion, espera, operacion + espera


def recomendar(detalle_variante):
    """Aplica la regla del README a las filas (escenario, m) de una variante."""
    def fila(e, m):
        return next(d for d in detalle_variante if d["escenario"] == e and d["multiplicador"] == m)

    ranking = {m: sorted(ESCENARIOS_SENS, key=lambda e: fila(e, m)["costo_total"]) for m in MULTIPLICADORES}
    cumplen = [e for e in ESCENARIOS_SENS if fila(e, 1.2)["R_porc_abajo"] < PC.UMBRAL_PCT_ABAJO]
    crecimiento = min(cumplen, key=lambda e: fila(e, 1.2)["costo_operacion"]) if cumplen else "ninguno"
    return ranking, ranking[1.0][0], crecimiento


# ---------------------------------------------------------------------------
# Corrida
# ---------------------------------------------------------------------------
def simular_variante(v):
    """Resúmenes (escenario, m) de una variante: los escenarios con 30 réplicas y la grilla del límite con 10."""
    archivo = os.path.join(CARPETA_CONTROL, clave(v).replace("|", "__").replace("%", "pct").replace(" ", "_") + ".json")
    if os.path.exists(archivo):
        with open(archivo, encoding="utf-8") as f:
            guardado = json.load(f)
        return ({tuple(json.loads(k)): x for k, x in guardado["principal"].items()},
                {tuple(json.loads(k)): x for k, x in guardado["limite"].items()})
    inicio = time.time()
    principal = {(e, m): config_variante(e, m, v[3]) for e in ESCENARIOS_SENS for m in MULTIPLICADORES}
    limites = {(e, m): config_variante(e, m, v[3]) for e, grilla in GRILLA_LIMITE.items() for m in grilla}
    res_p = {k: E.resumen(k[0], k[1], x) for k, x in S.correr_lote(principal, P.N_REPLICAS).items()}
    res_l = {k: E.resumen(k[0], k[1], x) for k, x in S.correr_lote(limites, REPLICAS_LIMITE).items()}
    os.makedirs(CARPETA_CONTROL, exist_ok=True)
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump({"principal": {json.dumps(list(k)): x for k, x in res_p.items()},
                   "limite": {json.dumps(list(k)): x for k, x in res_l.items()}}, f)
    print(f"  {v[1]} · {v[2]}: {time.time() - inicio:.0f} s", flush=True)
    return res_p, res_l


def correr():
    resumen_sim, resumen_lim = {}, {}
    for v in VARIANTES:
        if v[0] in SOLO_ECONOMIA:
            continue
        res_p, res_l = simular_variante(v)
        resumen_sim.update({(clave(v), e, m): x for (e, m), x in res_p.items()})
        resumen_lim.update({(clave(v), e, m): x for (e, m), x in res_l.items()})

    detalle, filas_limite, filas_resumen = [], [], []
    for v in VARIANTES:
        id_sim = clave(variante_simulada(v))
        filas_v = []
        for e in ESCENARIOS_SENS:
            for m in MULTIPLICADORES:
                s = resumen_sim[(id_sim, e, m)]
                operacion, espera, total = costos(e, m, s, v[3])
                fila = {"supuesto": v[1], "nivel": v[2], "escenario": e, "multiplicador": m,
                        "costo_operacion": operacion, "costo_espera": espera, "costo_total": total,
                        "R_horas_pasajero": s["R_horas_pasajero"], "R_total_medio": s["R_total_medio"],
                        "R_total_p95": s["R_total_p95"], "R_quedan_abajo": s["R_quedan_abajo"],
                        "R_porc_abajo": s["R_porc_abajo"], "R_trenes_sobre_capacidad": s["R_trenes_sobre_capacidad"],
                        "bol_Wq": s["bol_Wq"], "bol_Lq_peak": s["bol_Lq_peak"], "bol_rho_peak": s["bol_rho_peak"],
                        "tornR_Wq": s["tornR_Wq"], "tornR_rho_peak": s["tornR_rho_peak"],
                        "tornN_Wq": s["tornN_Wq"], "tornN_rho_peak": s["tornN_rho_peak"],
                        "N_total_medio": s["N_total_medio"], "N_porc_abajo": s["N_porc_abajo"]}
                fila.update({f"indice_{c}": x for c, x in indices_saturacion(s).items()})
                filas_v.append(fila)
        detalle += filas_v

        lim = {}
        for e, grilla in GRILLA_LIMITE.items():
            filas_e = [resumen_lim[(id_sim, e, m)] for m in grilla]
            lim[e] = limite_tren(filas_e)
            for f in filas_e:
                filas_limite.append({"supuesto": v[1], "nivel": v[2], "escenario": e, "multiplicador": f["multiplicador"],
                                     "R_porc_abajo": f["R_porc_abajo"], "R_quedan_abajo": f["R_quedan_abajo"]})

        ranking, hoy, crecimiento = recomendar(filas_v)
        base1 = next(f for f in filas_v if f["escenario"] == "Base" and f["multiplicador"] == 1.0)
        e4_1 = next(f for f in filas_v if f["escenario"] == "E4" and f["multiplicador"] == 1.0)
        e4_12 = next(f for f in filas_v if f["escenario"] == "E4" and f["multiplicador"] == 1.2)
        c_base = cuello(resumen_sim[(id_sim, "Base", 1.0)])
        c_e4 = cuello(resumen_sim[(id_sim, "E4", 1.2)])
        filas_resumen.append({
            "supuesto": v[1], "nivel": v[2],
            "cuello_base_x1": c_base[0], "indice_cuello_base_x1": c_base[1],
            "segundo_base_x1": c_base[2], "indice_segundo_base_x1": c_base[3],
            "cuello_E4_x1_2": c_e4[0], "indice_cuello_E4_x1_2": c_e4[1],
            "limite_tren_base_m": lim["Base"][0], "limite_tren_base": lim["Base"][1],
            "limite_tren_E4_m": lim["E4"][0], "limite_tren_E4": lim["E4"][1],
            "ranking_x1": " < ".join(ranking[1.0]), "ranking_x1_2": " < ".join(ranking[1.2]),
            "recomendacion_hoy": hoy, "recomendacion_x1_2": crecimiento,
            "ahorro_E4_vs_base_x1": base1["costo_total"] - e4_1["costo_total"],
            "R_total_medio_base_x1": base1["R_total_medio"], "R_total_medio_E4_x1": e4_1["R_total_medio"],
            "bol_Wq_base_x1": base1["bol_Wq"], "R_quedan_abajo_E4_x1_2": e4_12["R_quedan_abajo"],
        })

    # ¿Cambia algo respecto de los valores actuales?
    ref = filas_resumen[0]
    for f in filas_resumen:
        f["cambia_cuello"] = f["cuello_base_x1"] != ref["cuello_base_x1"] or f["cuello_E4_x1_2"] != ref["cuello_E4_x1_2"]
        f["cambia_limite"] = any(
            (f[k] is None) != (ref[k] is None) or (f[k] is not None and abs(f[k] - ref[k]) > TOLERANCIA_LIMITE)
            for k in ("limite_tren_base_m", "limite_tren_E4_m"))
        f["cambia_ranking"] = f["ranking_x1"] != ref["ranking_x1"] or f["ranking_x1_2"] != ref["ranking_x1_2"]
        f["cambia_recomendacion"] = (f["recomendacion_hoy"] != ref["recomendacion_hoy"]
                                     or f["recomendacion_x1_2"] != ref["recomendacion_x1_2"])
    return filas_resumen, detalle, filas_limite


def rango_valor_tiempo(detalle):
    """Con los resultados de referencia, barre el valor del tiempo y dice qué escenario gana en cada tramo."""
    ref = [d for d in detalle if d["supuesto"] == VARIANTES[0][1]]
    filas = []
    for m in MULTIPLICADORES:
        actual, desde = None, 0
        for vt in range(0, 20_001, 10):
            ganador = min((d for d in ref if d["multiplicador"] == m),
                          key=lambda d: d["costo_operacion"] + d["R_horas_pasajero"] * vt)["escenario"]
            if ganador != actual:
                if actual is not None:
                    filas.append({"multiplicador": m, "escenario_menor_costo_total": actual,
                                  "valor_tiempo_desde": desde, "valor_tiempo_hasta": vt - 10})
                actual, desde = ganador, vt
        filas.append({"multiplicador": m, "escenario_menor_costo_total": actual,
                      "valor_tiempo_desde": desde, "valor_tiempo_hasta": "20000 o más"})
    return filas


def main():
    inicio = time.time()
    resumen, detalle, limite = correr()
    vt = rango_valor_tiempo(detalle)
    S.guardar_csv(resumen, "sensibilidad_resumen.csv")
    S.guardar_csv(detalle, "sensibilidad_detalle.csv")
    S.guardar_csv(limite, "sensibilidad_limite.csv")
    S.guardar_csv(vt, "sensibilidad_valor_tiempo.csv")

    def si(x):
        return "SÍ" if x else "no"

    print(f"{'Supuesto':27} {'Nivel':12} {'Cuello base':16} {'Lím. base':>9} {'Lím. E4':>8} {'Ahorro E4':>9} "
          f"{'Hoy':>4} {'×1,2':>5}  Cambia: cuello/límite/ranking/recom.")
    for f in resumen:
        print(f"{f['supuesto']:27} {f['nivel']:12} {f['cuello_base_x1']:16} {f['limite_tren_base']:>9} "
              f"{f['limite_tren_E4']:>8} {f['ahorro_E4_vs_base_x1'] / 1e6:9.2f} {f['recomendacion_hoy']:>4} "
              f"{f['recomendacion_x1_2']:>5}  {si(f['cambia_cuello'])}/{si(f['cambia_limite'])}/"
              f"{si(f['cambia_ranking'])}/{si(f['cambia_recomendacion'])}")
    print("\nRanking por costo total (×1,0 | ×1,2):")
    for f in resumen:
        print(f"  {f['supuesto']:27} {f['nivel']:12} {f['ranking_x1']:38} | {f['ranking_x1_2']}")
    print("\nEscenario de menor costo total según el valor del tiempo ($/h):")
    for f in vt:
        print(f"  ×{f['multiplicador']:.1f}  {f['escenario_menor_costo_total']:5} de {f['valor_tiempo_desde']} a {f['valor_tiempo_hasta']}")
    print(f"({time.time() - inicio:.0f} s)")
    shutil.rmtree(CARPETA_CONTROL, ignore_errors=True)


if __name__ == "__main__":
    main()
