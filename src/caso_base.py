"""Caso base: 30 réplicas con los parámetros de parametros.py y tablas CSV en resultados/.

Uso (desde la raíz del repositorio):
    python src/caso_base.py

Archivos que genera:
    resultados/base_estaciones.csv     λ, W, Wq (media y p95), L, Lq, ρ por estación (ventana y hora peak), IC 95 %
    resultados/base_clases.csv         W, Wq y Wq p95 por clase de pasajero y estación, IC 95 %
    resultados/base_tiempo_total.csv   tiempo en la red y tiempo total hasta la salida del tren, por clase
    resultados/base_trenes_rancagua.csv  pasajeros por tren vs capacidad (717)
    resultados/base_trenes_nos.csv       pasajeros por tren vs capacidad (1.024)
"""
import time

import parametros as P
import simulacion as S


def imprimir_resumen(estaciones, tiempo_total, trenes_r, trenes_n):
    print("\nPor estación (17:30–20:30; 'peak' = 18:30–19:30), media de las réplicas ± IC 95 %")
    print(f"{'Estación':14} {'λ pax/min':>9} {'Wq min':>12} {'Wq p95':>7} {'W min':>6} "
          f"{'Lq':>7} {'Lq peak':>13} {'ρ':>5} {'ρ peak':>6}")
    for f in estaciones:
        print(f"{f['estacion']:14} {f['lambda']:9.2f} {f['Wq']:6.2f} ±{f['Wq_ic95']:4.2f} {f['Wq_p95']:7.2f} "
              f"{f['W']:6.2f} {f['Lq']:7.1f} {f['Lq_peak']:6.1f} ±{f['Lq_peak_ic95']:5.1f} "
              f"{f['rho']:5.2f} {f['rho_peak']:6.2f}")

    print("\nTiempo total hasta la salida del tren (min), por clase")
    for f in tiempo_total:
        print(f"{f['clase']:11} ({f['servicio']:8}) n ≈ {f['n']:6.0f} · en la red {f['en_red']:5.1f} · "
              f"total {f['total']:5.1f} ± {f['total_ic95']:.1f} · p95 {f['total_p95']:5.1f}")

    print("\nTrenes a Rancagua (capacidad 717): pasajeros que quieren subir vs suben")
    print(f"{'Salida':6} {'Ventana':>7} {'Quieren':>8} {'Suben':>6} {'Exceso':>7} {'Máx':>5} {'% rép. sobre cap.':>17}")
    for f in trenes_r:
        print(f"{f['salida']:6} {f['ventana_min']:7.1f} {f['demanda']:8.0f} {f['suben']:6.0f} "
              f"{f['exceso']:7.0f} {f['demanda_max']:5d} {f['porc_replicas_sobre_capacidad']:17.0f}")

    medidos_n = [f for f in trenes_n if P.VENTANA_MEDICION[0] <= P.hora(int(f["salida"][:2]), int(f["salida"][3:])) <= P.FIN_LLEGADAS]
    peor = max(medidos_n, key=lambda f: f["demanda"])
    print(f"\nTren Nos (capacidad 1.024): el más cargado sale {peor['salida']} con {peor['demanda']:.0f} pax en promedio "
          f"(máx. {peor['demanda_max']}); trenes sobre capacidad: "
          f"{sum(f['porc_replicas_sobre_capacidad'] > 0 for f in trenes_n)}")


def main():
    inicio = time.time()
    config = P.config_base()
    print(f"Caso base: {P.N_REPLICAS} réplicas · f boletería = {config['fraccion_boleteria']:.1%} · "
          f"bancaria = {config['fraccion_bancaria']:.0%}")
    resultados = S.correr(config, P.N_REPLICAS, mostrar_avance=True)

    pendientes = sum(r["pendientes"] for r in resultados)
    sin_tren = sum(r["sin_tren"] for r in resultados)
    if pendientes or sin_tren:
        print(f"AVISO: {pendientes} pasajeros quedaron en el sistema y {sin_tren} no alcanzaron tren.")

    estaciones = S.tabla_nodos(resultados)
    clases = S.tabla_clases(resultados)
    tiempo_total = S.tabla_tiempo_total(resultados)
    trenes_r = S.tabla_trenes(resultados, "Rancagua")
    trenes_n = S.tabla_trenes(resultados, "Nos")

    for filas, nombre in ((estaciones, "base_estaciones.csv"), (clases, "base_clases.csv"),
                          (tiempo_total, "base_tiempo_total.csv"),
                          (trenes_r, "base_trenes_rancagua.csv"), (trenes_n, "base_trenes_nos.csv")):
        S.guardar_csv(filas, nombre)

    imprimir_resumen(estaciones, tiempo_total, trenes_r, trenes_n)
    print(f"\nTablas guardadas en {S.RESULTADOS} ({time.time() - inicio:.0f} s)")


if __name__ == "__main__":
    main()
