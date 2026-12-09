"""Evaluación económica del servicio Alameda–Rancagua, día hábil completo (PLAN.md, sección 8).

Por escenario (y con demanda ×1,0 y ×1,2):
  Ingresos       = pasajeros del día × tarifa efectiva ($2.205, parametros.tarifa_efectiva_rancagua()).
                   Las mejoras no generan demanda nueva (supuesto conservador): el ingreso no cambia.
  Costo trenes   = viajes del día × 82 km × costo por tren-km. Cada salida extra suma 2 viajes (ida y
                   regreso); cada salida con unidad doble suma 2 viajes de la unidad acoplada al 80 %.
  Personal       = boleteros + resto del personal de estaciones (+ 2 boleteros media jornada en E1).
  Equipos        = (torniquetes + puestos de boletería) × (amortización + mantención) / 365.
  Comisión       = pasajeros que pagan con tarjeta bancaria × tarifa × 1,5 % (+ campaña prorrateada en E2).
  Margen diario  = ingresos − costo de operación.
  Costo espera   = horas-pasajero de la punta (simuladas: entrada a la estación → salida del tren) × valor
                   del tiempo. La espera de la mañana es despreciable (observado: casi no hay fila).
  Costo total    = costo de operación + costo de espera (función objetivo del ramo).

Entrada: resultados/escenarios_resumen.csv (de escenarios.py).
Salida:  resultados/economia_escenarios.csv y economia_sensibilidad.csv
"""
import csv
import os

import escenarios as E
import parametros as P
import simulacion as S

TARIFA = P.tarifa_efectiva_rancagua()
GRILLA_TREN_KM = list(range(5_000, 16_001, 1_000))


def leer_resumen():
    ruta = os.path.join(S.RESULTADOS, "escenarios_resumen.csv")
    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for fila in filas:
        for k, v in fila.items():
            try:
                fila[k] = float(v)
            except ValueError:
                pass
    return filas


def costos_operacion(escenario, multiplicador, costo_tren_km=P.COSTO_TREN_KM, fraccion_bancaria=P.FRACCION_BANCARIA):
    """Desglose del costo diario de operación ($/día) de un escenario.

    `fraccion_bancaria`: quién paga con tarjeta bancaria sin campaña (sensibilidad.py la mueve); con la
    campaña (E2, E5) la meta del 25 % no cambia.
    """
    pax_dia = P.PAX_DIA_RANCAGUA * multiplicador
    cambios = E.CAMBIOS[escenario]
    viajes = P.VIAJES_DIA + P.VIAJES_POR_SALIDA * len(cambios.get("salidas", []))
    viajes_acoplados = P.VIAJES_POR_SALIDA * len(cambios.get("dobles", []))
    trenes = (viajes + P.FACTOR_UNIDAD_ACOPLADA * viajes_acoplados) * P.KM_ALAMEDA_RANCAGUA * costo_tren_km

    boleteros = P.PUESTOS_BOLETERIA * P.TURNOS_BOLETERIA * P.COSTO_BOLETERO_MES / P.DIAS_MES
    extra_e1 = (P.BOLETEROS_EXTRA_E1 * P.JORNADA_EXTRA_E1 * P.COSTO_BOLETERO_MES / P.DIAS_MES
                if cambios.get("boleterias") else 0.0)
    otros = P.OTRO_PERSONAL * P.COSTO_OTRO_PERSONAL_MES / P.DIAS_MES
    equipos = ((P.N_TORNIQUETES_LINEA * P.COSTO_TORNIQUETE + P.PUESTOS_BOLETERIA * P.COSTO_PUESTO_BOLETERIA)
               * (1 / P.VIDA_UTIL_EQUIPOS + P.MANTENCION_EQUIPOS) / P.DIAS_ANIO)
    bancaria = P.FRACCION_BANCARIA_E2 if cambios.get("bancaria") else fraccion_bancaria
    comision = pax_dia * bancaria * TARIFA * P.COMISION_BANCARIA
    campana = P.COSTO_CAMPANA_E2 / P.DIAS_HABILES_ANIO if cambios.get("bancaria") else 0.0
    partes = {"costo_trenes": trenes, "costo_boleteros": boleteros + extra_e1, "costo_otro_personal": otros,
              "costo_equipos": equipos, "costo_comision_bancaria": comision + campana}
    partes["costo_operacion"] = sum(partes.values())
    partes["tren_km"] = (viajes + viajes_acoplados) * P.KM_ALAMEDA_RANCAGUA
    partes["tren_km_equivalente"] = (viajes + P.FACTOR_UNIDAD_ACOPLADA * viajes_acoplados) * P.KM_ALAMEDA_RANCAGUA
    return partes


def evaluar(filas_sim):
    filas = []
    for s in filas_sim:
        e, m = s["escenario"], s["multiplicador"]
        ingresos = P.PAX_DIA_RANCAGUA * m * TARIFA
        c = costos_operacion(e, m)
        espera = s["R_horas_pasajero"] * P.VALOR_TIEMPO_HORA
        filas.append({"escenario": e, "descripcion": E.DESCRIPCION[e], "multiplicador": m,
                      "pax_dia": P.PAX_DIA_RANCAGUA * m, "ingresos": ingresos, **c,
                      "margen": ingresos - c["costo_operacion"],
                      "margen_porc": 100 * (ingresos - c["costo_operacion"]) / ingresos,
                      "horas_pasajero_punta": s["R_horas_pasajero"], "costo_espera": espera,
                      "costo_total": c["costo_operacion"] + espera,
                      "tiempo_total_medio_min": s["R_total_medio"], "quedan_abajo": s["R_quedan_abajo"],
                      "Wq_boleteria": s["bol_Wq"], "trenes_sobre_capacidad": s.get("R_trenes_sobre_capacidad", 0)})
    # Diferencias contra el caso base con la misma demanda.
    for fila in filas:
        base = next(x for x in filas if x["escenario"] == "Base" and x["multiplicador"] == fila["multiplicador"])
        for k in ("costo_operacion", "costo_espera", "costo_total", "margen", "horas_pasajero_punta"):
            fila["delta_" + k] = fila[k] - base[k]
    return filas


def sensibilidad():
    """Margen diario (demanda actual) según el costo por tren-km, y el punto de equilibrio de cada escenario."""
    filas = []
    for e in E.ESCENARIOS:
        ingresos = P.PAX_DIA_RANCAGUA * TARIFA
        fijo = costos_operacion(e, 1.0, 0)["costo_operacion"]            # todo menos los trenes
        tren_km = costos_operacion(e, 1.0)["tren_km_equivalente"]
        fila = {"escenario": e, "equilibrio_costo_tren_km": (ingresos - fijo) / tren_km}
        for c in GRILLA_TREN_KM:
            fila[f"margen_{c}"] = ingresos - costos_operacion(e, 1.0, c)["costo_operacion"]
        filas.append(fila)
    return filas


def recomendar(filas):
    """Escenario de menor costo total con la demanda actual que además resiste la demanda ×1,2."""
    def total(e, m):
        return next(x for x in filas if x["escenario"] == e and x["multiplicador"] == m)["costo_total"]
    orden = sorted(E.ESCENARIOS, key=lambda e: total(e, 1.0))
    return orden, {e: (total(e, 1.0), total(e, 1.2)) for e in E.ESCENARIOS}


def main():
    filas = evaluar(leer_resumen())
    sens = sensibilidad()
    S.guardar_csv(filas, "economia_escenarios.csv")
    S.guardar_csv(sens, "economia_sensibilidad.csv")

    def mm(x):
        return f"{x / 1e6:7.2f}"

    print(f"Tarifa efectiva ${TARIFA:,.0f} · costo tren-km ${P.COSTO_TREN_KM:,} · valor del tiempo ${P.VALOR_TIEMPO_HORA:,}/h")
    print(f"{'Esc.':5} {'Dem':>4} {'Ingreso':>8} {'Operac.':>8} {'Margen':>8} {'Marg%':>6} {'Espera':>7} "
          f"{'Total':>8} {'ΔOper':>7} {'ΔEspera':>8} {'ΔTotal':>7}   (millones de $ por día)")
    for f in filas:
        print(f"{f['escenario']:5} {f['multiplicador']:4.1f} {mm(f['ingresos'])} {mm(f['costo_operacion'])} "
              f"{mm(f['margen'])} {f['margen_porc']:6.1f} {mm(f['costo_espera'])} {mm(f['costo_total'])} "
              f"{mm(f['delta_costo_operacion'])} {mm(f['delta_costo_espera'])} {mm(f['delta_costo_total'])}")
    print("\nPunto de equilibrio (margen = 0) en $/tren-km:",
          ", ".join(f"{x['escenario']} {x['equilibrio_costo_tren_km']:,.0f}" for x in sens))
    orden, totales = recomendar(filas)
    print("Orden por costo total (demanda actual):", " < ".join(orden))


if __name__ == "__main__":
    main()
