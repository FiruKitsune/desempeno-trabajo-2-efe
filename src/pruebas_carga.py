"""Pruebas de carga: límite máximo de demanda de cada estación y del sistema (PLAN.md, sección 6).

Se multiplica TODA la demanda (Rancagua y Nos, todos los bloques) por m = 0,8; 0,9; …; 2,0, con 10 réplicas
por punto, en el caso base y en cada escenario de mejora (así se ve el nuevo límite que deja cada mejora).

Criterio de saturación (un componente “falla” en m si el promedio de las réplicas cumple):

  Boletería      Wq > 10 min  o  Lq de la hora peak > 20 personas.
                 10 min: el intervalo típico entre salidas en la punta es de 10–20 min; quien espera más de
                 10 min en la boletería pierde el tren que pensaba tomar. 20 personas: la fila más larga
                 observada. No se usa ρ peak ≥ 0,95: con la demanda actual la boletería ya trabaja al 98 % en
                 el peak y la fila observada (5–20) es la que la gente tolera; en un peak de 1 h la fila crece
                 y se vacía, así que lo que importa al pasajero es la espera, no la utilización.
  Torniquetes    Wq > 0,5 min  o  ρ peak ≥ 0,95. Una fila de más de 30 s en un torniquete ya se nota como
                 congestión, y con ρ ≥ 0,95 en flujo continuo la fila crece sin control.
  Trenes         ≥ 1 % de los pasajeros del servicio no cabe en el tren que quería y tiene que esperar el
                 siguiente. El 1 % tolera algún caso aislado de una réplica; por encima es un problema sistemático.

Límite de un componente: el mayor m de la grilla en que ni él ni ningún m menor falla. Si falla ya en 0,8 el
límite es “< 0,8”; si nunca falla, “> 2,0”. Límite del sistema = el menor de los componentes.

Uso:  python src/pruebas_carga.py  → resultados/carga_detalle.csv, carga_trenes.csv, carga_limites.csv
"""
import time

import escenarios as E
import parametros as P
import simulacion as S

GRILLA = [round(0.8 + 0.1 * i, 1) for i in range(13)]   # 0,8 … 2,0
REPLICAS_CARGA = 10

UMBRAL_WQ_BOLETERIA = 10.0
UMBRAL_LQ_BOLETERIA = 20.0
UMBRAL_WQ_TORNIQUETE = 0.5
UMBRAL_RHO = 0.95
UMBRAL_PCT_ABAJO = 1.0

COMPONENTES = ["Boletería R", "Torniquetes R", "Trenes Rancagua", "Torniquetes N", "Trenes Nos"]


def falla(componente, fila):
    """¿El componente está saturado en este punto de carga? (fila = promedios de las réplicas)."""
    if componente == "Boletería R":
        return fila["bol_Wq"] > UMBRAL_WQ_BOLETERIA or fila["bol_Lq_peak"] > UMBRAL_LQ_BOLETERIA
    if componente == "Torniquetes R":
        return fila["tornR_Wq"] > UMBRAL_WQ_TORNIQUETE or fila["tornR_rho_peak"] >= UMBRAL_RHO
    if componente == "Torniquetes N":
        return fila["tornN_Wq"] > UMBRAL_WQ_TORNIQUETE or fila["tornN_rho_peak"] >= UMBRAL_RHO
    if componente == "Trenes Rancagua":
        return fila["R_pct_abajo"] >= UMBRAL_PCT_ABAJO
    if componente == "Trenes Nos":
        return fila["N_pct_abajo"] >= UMBRAL_PCT_ABAJO
    raise ValueError(componente)


def limite(filas_escenario, componente):
    """Mayor m de la grilla sin falla en él ni en ningún m menor. Devuelve (valor numérico, texto)."""
    ultimo_ok = None
    for fila in sorted(filas_escenario, key=lambda f: f["multiplicador"]):
        if falla(componente, fila):
            break
        ultimo_ok = fila["multiplicador"]
    if ultimo_ok is None:
        return GRILLA[0] - 0.1, f"< {GRILLA[0]:.1f}".replace(".", ",")
    if ultimo_ok == GRILLA[-1]:
        return GRILLA[-1] + 0.1, f"> {GRILLA[-1]:.1f}".replace(".", ",")
    return ultimo_ok, f"{ultimo_ok:.1f}".replace(".", ",")


def correr_pruebas(escenarios=E.ESCENARIOS, n_replicas=REPLICAS_CARGA):
    trabajos = {(e, m): E.config_escenario(e, m) for e in escenarios for m in GRILLA}
    resultados = S.correr_lote(trabajos, n_replicas)
    detalle, trenes = [], []
    for (e, m), res in resultados.items():
        detalle.append(E.resumen(e, m, res))
        for t in S.tabla_trenes(res, "Rancagua"):
            trenes.append({"escenario": e, "multiplicador": m, **t})
    limites = []
    for e in escenarios:
        filas = [f for f in detalle if f["escenario"] == e]
        valores = {c: limite(filas, c) for c in COMPONENTES}
        minimo = min(v[0] for v in valores.values())
        primeros = [c for c, v in valores.items() if v[0] == minimo]
        for c, (valor, texto) in valores.items():
            limites.append({"escenario": e, "componente": c, "limite_m": valor, "limite": texto,
                            "falla_primero": c in primeros})
    return detalle, trenes, limites


def main():
    inicio = time.time()
    detalle, trenes, limites = correr_pruebas()
    S.guardar_csv(detalle, "carga_detalle.csv")
    S.guardar_csv(trenes, "carga_trenes.csv")
    S.guardar_csv(limites, "carga_limites.csv")

    print("Prueba de carga del caso base (10 réplicas por punto)")
    print(f"{'m':>4} {'Wq bol':>7} {'ρpk bol':>7} {'Wq tR':>6} {'ρpk tR':>6} {'Wq tN':>6} {'ρpk tN':>6} "
          f"{'% abajo R':>9} {'% abajo N':>9} {'pax 19:40':>9}")
    for f in sorted((f for f in detalle if f["escenario"] == "Base"), key=lambda f: f["multiplicador"]):
        t1940 = next(t for t in trenes if t["escenario"] == "Base" and t["multiplicador"] == f["multiplicador"]
                     and t["salida"] == "19:40")
        print(f"{f['multiplicador']:4.1f} {f['bol_Wq']:7.1f} {f['bol_rho_peak']:7.2f} {f['tornR_Wq']:6.2f} "
              f"{f['tornR_rho_peak']:6.2f} {f['tornN_Wq']:6.2f} {f['tornN_rho_peak']:6.2f} "
              f"{f['R_pct_abajo']:9.1f} {f['N_pct_abajo']:9.1f} {t1940['demanda']:9.0f}")
    print("\nLímite de demanda (múltiplo de la actual) por componente")
    print(f"{'Escenario':9} " + " ".join(f"{c:>15}" for c in COMPONENTES))
    for e in E.ESCENARIOS:
        fila = {l["componente"]: l for l in limites if l["escenario"] == e}
        print(f"{e:9} " + " ".join(f"{fila[c]['limite'] + (' *' if fila[c]['falla_primero'] else ''):>15}"
                                   for c in COMPONENTES))
    print("* falla primero")
    print(f"({time.time() - inicio:.0f} s)")


if __name__ == "__main__":
    main()
