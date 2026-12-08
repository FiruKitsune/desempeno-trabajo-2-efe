"""Escenarios de mejora: base y E1–E5, con la demanda actual y con demanda ×1,2 (PLAN.md, sección 7).

    Base  2 boleterías, 10 % paga con tarjeta bancaria, itinerario actual
    E1    abrir las 4 boleterías en punta
    E2    fomentar la tarjeta bancaria: recarga 4,0 % → 2,0 %, bancaria 10 % → 25 % (validación más lenta)
    E3    salida adicional a Rancagua a las 19:20
    E4    E1 + E3
    E5    E2 + E3
    E6a   E4 + unidad doble en las salidas de 18:00, 19:20 y 20:15
    E6b   E4 + tres salidas simples adicionales: 17:45, 19:10 y 20:00

¿Por qué ×1,2? Rancagua pasó de 29.070 pax/día (jul-2025) a 30.670 (abr-2026): +5,5 % en 9 meses
≈ +7,4 % anual; a ese ritmo la demanda sube 20 % en unos 2,5 años.

Uso:  python src/escenarios.py   → resultados/escenarios_resumen.csv y escenarios_trenes.csv
"""
import time

import parametros as P
import simulacion as S

DESCRIPCION = {
    "Base": "Situación actual",
    "E1": "4 boleterías en punta",
    "E2": "Fomento tarjeta bancaria",
    "E3": "Salida extra 19:20",
    "E4": "E1 + E3",
    "E5": "E2 + E3",
    "E6a": "E4 + unidad doble 18:00, 19:20 y 20:15",
    "E6b": "E4 + salidas extra 17:45, 19:10 y 20:00",
}
ESCENARIOS = list(DESCRIPCION)
MULTIPLICADORES = [1.0, 1.2]

# Qué cambia cada escenario respecto de la situación actual.
CAMBIOS = {
    "Base": {},
    "E1": {"boleterias": True},
    "E2": {"bancaria": True},
    "E3": {"salidas": [P.SALIDA_EXTRA_E3]},
    "E4": {"boleterias": True, "salidas": [P.SALIDA_EXTRA_E3]},
    "E5": {"bancaria": True, "salidas": [P.SALIDA_EXTRA_E3]},
    "E6a": {"boleterias": True, "salidas": [P.SALIDA_EXTRA_E3], "dobles": P.DOBLES_E6A},
    "E6b": {"boleterias": True, "salidas": [P.SALIDA_EXTRA_E3] + P.SALIDAS_EXTRA_E6B},
}


def config_escenario(nombre, multiplicador=1.0):
    """Configuración (diccionario para modelo.py) del escenario pedido, con la demanda multiplicada."""
    cambios = CAMBIOS[nombre]
    c = P.config_base()
    c["multiplicador_demanda"] = multiplicador
    if cambios.get("boleterias"):
        c["servidores_boleteria"] = P.SERVIDORES_BOLETERIA_E1
    if cambios.get("bancaria"):
        c["fraccion_boleteria"] = P.FRACCION_BOLETERIA_E2
        c["fraccion_bancaria"] = P.FRACCION_BANCARIA_E2
    c["salidas_rancagua"] = sorted(c["salidas_rancagua"] + cambios.get("salidas", []))
    c["dobles_rancagua"] = list(cambios.get("dobles", []))
    return c


def resumen(nombre, multiplicador, resultados):
    """Indicadores clave de un escenario (media e IC 95 % sobre las réplicas)."""
    fila = {"escenario": nombre, "descripcion": DESCRIPCION[nombre], "multiplicador": multiplicador}

    def agregar(clave, valores):
        fila[clave], fila[clave + "_ic95"] = S.media_ic(valores)

    for estacion, corto in (("Boletería R", "bol"), ("Torniquetes R", "tornR"), ("Andén R", "andenR"),
                            ("Torniquetes N", "tornN"), ("Andén N", "andenN")):
        for m in ("W", "Wq", "Wq_p95", "Lq", "Lq_peak", "rho", "rho_peak"):
            agregar(f"{corto}_{m}", [r["nodos"][estacion][m] for r in resultados])
    for clase in ("Recarga", "TarjetaEFE", "Bancaria", "Nos"):
        agregar(f"total_{clase}", [r["clases"][clase]["total"] for r in resultados])
    for servicio, corto in (("Rancagua", "R"), ("Nos", "N")):
        for m in ("n", "quedan_abajo", "porc_abajo", "horas_pasajero", "total_medio", "total_p95"):
            agregar(f"{corto}_{m}", [r["servicios"][servicio][m] for r in resultados])
    # Trenes a Rancagua cuya demanda media supera la capacidad (exceso medio ≥ 1 pasajero).
    trenes = S.tabla_trenes(resultados, "Rancagua")
    sobre = [t for t in trenes if t["exceso"] >= 1.0]
    fila["R_trenes_sobre_capacidad"] = len(sobre)
    fila["R_salidas_sobre_capacidad"] = " ".join(t["salida"] for t in sobre) or "ninguna"
    return fila


def correr_escenarios(n_replicas=P.N_REPLICAS):
    """Corre todos los escenarios con las dos demandas y devuelve (filas de resumen, filas de trenes)."""
    trabajos = {(e, m): config_escenario(e, m) for m in MULTIPLICADORES for e in ESCENARIOS}
    resultados = S.correr_lote(trabajos, n_replicas)
    filas, trenes = [], []
    for (e, m), res in resultados.items():
        filas.append(resumen(e, m, res))
        for t in S.tabla_trenes(res, "Rancagua"):
            trenes.append({"escenario": e, "multiplicador": m, **t})
    return filas, trenes


def main():
    inicio = time.time()
    filas, trenes = correr_escenarios()
    S.guardar_csv(filas, "escenarios_resumen.csv")
    S.guardar_csv(trenes, "escenarios_trenes.csv")
    print(f"{'Esc.':5} {'Dem.':>4} {'Wq bol':>7} {'Lq pk':>6} {'ρpk bol':>7} {'T total R':>9} {'Abajo R':>8} {'T total N':>9}")
    for f in filas:
        print(f"{f['escenario']:5} {f['multiplicador']:4.1f} {f['bol_Wq']:7.2f} {f['bol_Lq_peak']:6.1f} "
              f"{f['bol_rho_peak']:7.2f} {f['R_total_medio']:9.1f} {f['R_quedan_abajo']:8.0f} {f['N_total_medio']:9.1f}")
    print(f"({time.time() - inicio:.0f} s)")


if __name__ == "__main__":
    main()
