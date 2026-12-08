"""Calibración de la fracción de pasajeros de Rancagua que pasa por boletería (PLAN.md, sección 4.5).

Por qué se calibra: no hay dato público de cuántos recargan en Alameda. Sí hay una observación
directa del integrante: en la tarde la fila de la boletería tiene entre 5 y 20 personas. Se busca la
fracción f que hace que el Lq promedio de la boletería en la hora peak (18:30–19:30) quede cerca de
10, el centro del rango observado (calibración inversa).

Método:
  1. Barrido de f en una grilla, con 30 réplicas por valor y las mismas semillas (números aleatorios
     comunes: la curva Lq(f) queda suave y comparable entre puntos).
  2. Interpolación lineal entre los dos puntos de la grilla que encierran Lq = 10.
  3. Se redondea a 0,1 punto porcentual y se verifica corriendo ese valor.

Salida: resultados/calibracion_fraccion_boleteria.csv. El valor final se copia a mano a
parametros.FRACCION_BOLETERIA (así queda fijo y documentado, sin depender de este script).
"""
import simulacion as S
import parametros as P

META_LQ = 10.0
RANGO_OBSERVADO = (5.0, 20.0)
GRILLA = [0.030, 0.0325, 0.035, 0.0375, 0.040, 0.0425, 0.045]


def evaluar(f, n=P.N_REPLICAS):
    """Lq de boletería en la hora peak (media, IC) para la fracción f, y % de réplicas dentro de 5–20."""
    config = P.config_base()
    config["fraccion_boleteria"] = f
    resultados = S.correr(config, n)
    lq = [res["nodos"]["Boletería R"]["Lq_peak"] for res in resultados]
    wq = [res["nodos"]["Boletería R"]["Wq"] for res in resultados]
    rho = [res["nodos"]["Boletería R"]["rho_peak"] for res in resultados]
    media, ic = S.media_ic(lq)
    dentro = 100.0 * sum(RANGO_OBSERVADO[0] <= x <= RANGO_OBSERVADO[1] for x in lq) / len(lq)
    return {"fraccion_boleteria": f, "Lq_peak": media, "Lq_peak_ic95": ic,
            "porc_replicas_Lq_entre_5_y_20": dentro, "Wq_boleteria": S.media_ic(wq)[0],
            "rho_peak": S.media_ic(rho)[0]}


def main():
    filas = []
    for f in GRILLA:
        fila = evaluar(f)
        fila["tipo"] = "grilla"
        filas.append(fila)
        print(f"f = {f:.4f} → Lq peak = {fila['Lq_peak']:5.1f} ± {fila['Lq_peak_ic95']:.1f} · "
              f"ρ peak = {fila['rho_peak']:.2f} · réplicas en 5–20: {fila['porc_replicas_Lq_entre_5_y_20']:.0f} %")

    # Interpolación lineal entre los puntos que encierran la meta.
    elegido = None
    for x0, x1 in zip(filas, filas[1:]):
        if x0["Lq_peak"] <= META_LQ <= x1["Lq_peak"]:
            t = (META_LQ - x0["Lq_peak"]) / (x1["Lq_peak"] - x0["Lq_peak"])
            elegido = x0["fraccion_boleteria"] + t * (x1["fraccion_boleteria"] - x0["fraccion_boleteria"])
            break
    if elegido is None:   # la meta quedó fuera de la grilla: se toma el punto más cercano
        elegido = min(filas, key=lambda x: abs(x["Lq_peak"] - META_LQ))["fraccion_boleteria"]
    elegido = round(elegido, 3)

    verificacion = evaluar(elegido)
    verificacion["tipo"] = "elegido"
    filas.append(verificacion)
    ruta = S.guardar_csv(filas, "calibracion_fraccion_boleteria.csv")
    print(f"\nFracción calibrada: {elegido:.3f} → Lq peak = {verificacion['Lq_peak']:.1f} "
          f"± {verificacion['Lq_peak_ic95']:.1f} (meta {META_LQ:.0f}; observado 5–20)")
    print("Guardado en", ruta)


if __name__ == "__main__":
    main()
