"""¿Se puede resolver la boletería con las fórmulas del ramo? Comparación M/M/2 vs simulación.

La boletería es la estación más parecida a un modelo de libro (s = 2, una sola cola). Aun así:
  - M/M/2 con λ PROMEDIO de la punta (1,0 pax/min) da ρ = 0,92: la fórmula supone que esa carga dura para
    siempre y no ve que en el peak la carga supera la capacidad.
  - M/M/2 con λ del PEAK (1,29 pax/min) da ρ = 1,18 > 1: la fórmula dice que la fila crece sin límite
    (no hay estado estacionario). En la realidad el peak dura 1 h: la fila crece y después se vacía.
  - Además el servicio no es exponencial (triangular, CV² = 0,18): Allen–Cunneen corrige ×(1 + CV²)/2.
  - Y ninguna fórmula da lo que de verdad importa al pasajero: el tiempo hasta que SALE su tren, que depende
    del itinerario irregular, de la ventana de puertas aleatoria y de la capacidad del tren.

Salida: resultados/comparacion_formulas.csv y comparacion_formulas_bloques.csv
"""
import math

import numpy as np

import parametros as P
import simulacion as S

S_BOL = P.SERVIDORES_BOLETERIA
a_, c_, b_ = P.SERVICIO_BOLETERIA            # Triangular(mín, moda, máx)
MEDIA_SERVICIO = (a_ + c_ + b_) / 3
VAR_SERVICIO = (a_ ** 2 + b_ ** 2 + c_ ** 2 - a_ * b_ - a_ * c_ - b_ * c_) / 18
CV2_SERVICIO = VAR_SERVICIO / MEDIA_SERVICIO ** 2
MU = 1 / MEDIA_SERVICIO


def mms(lam, mu, s):
    """Indicadores de un M/M/s; si ρ ≥ 1 la cola no tiene estado estacionario (crece sin límite)."""
    a = lam / mu
    rho = a / s
    if rho >= 1:
        inf = float("inf")
        return {"rho": rho, "Lq": inf, "Wq": inf, "L": inf, "W": inf}
    cola = a ** s / math.factorial(s) / (1 - rho)
    c = cola / (sum(a ** k / math.factorial(k) for k in range(s)) + cola)
    lq = c * rho / (1 - rho)
    return {"rho": rho, "Lq": lq, "Wq": lq / lam, "L": lq + a, "W": lq / lam + 1 / mu}


def allen_cunneen(res):
    """M/G/s aproximado: Lq y Wq del M/M/s × (CV²_llegadas + CV²_servicio)/2, con llegadas Poisson (CV² = 1)."""
    factor = (1 + CV2_SERVICIO) / 2
    out = dict(res)
    out["Lq"] = res["Lq"] * factor
    out["Wq"] = res["Wq"] * factor
    out["L"] = out["Lq"] + res["rho"] * S_BOL
    out["W"] = out["Wq"] + 1 / MU
    return out


def main():
    f = P.FRACCION_BOLETERIA
    medidos = P.LAMBDA_RANCAGUA[1:]                       # bloques 17:30–20:30
    lam_prom = f * float(np.mean(medidos))
    lam_peak = f * max(P.LAMBDA_RANCAGUA)

    resultados = S.correr(P.config_base(), P.N_REPLICAS)
    bol = [r["nodos"]["Boletería R"] for r in resultados]

    def sim(clave):
        return S.media_ic([x[clave] for x in bol])

    filas = []
    for nombre, lam, res in (("M/M/2 con λ promedio", lam_prom, mms(lam_prom, MU, S_BOL)),
                             ("M/G/2 (Allen–Cunneen) con λ promedio", lam_prom, allen_cunneen(mms(lam_prom, MU, S_BOL))),
                             ("M/M/2 con λ del peak", lam_peak, mms(lam_peak, MU, S_BOL))):
        filas.append({"metodo": nombre, "lambda": lam, "rho": res["rho"], "Lq": res["Lq"],
                      "Wq": res["Wq"], "W": res["W"], "Lq_peak": float("nan")})
    filas.append({"metodo": "Simulación CIW (30 réplicas)", "lambda": sim("lambda")[0], "rho": sim("rho")[0],
                  "Lq": sim("Lq")[0], "Wq": sim("Wq")[0], "W": sim("W")[0], "Lq_peak": sim("Lq_peak")[0],
                  "Wq_ic95": sim("Wq")[1], "Lq_peak_ic95": sim("Lq_peak")[1], "rho_peak": sim("rho_peak")[0]})
    S.guardar_csv(filas, "comparacion_formulas.csv")

    # Bloque a bloque: la fórmula “instantánea” con el λ de cada bloque vs la fila simulada en ese bloque.
    bloques = []
    inicios = [0.0] + P.BLOQUES_FIN[:-1]
    for i, (t0, lam_r) in enumerate(zip(inicios, P.LAMBDA_RANCAGUA)):
        lam_b = f * lam_r
        teo = mms(lam_b, MU, S_BOL)
        lq_sim, ic = S.media_ic([x["Lq_bloques"][i] for x in bol])
        bloques.append({"bloque": f"{P.a_hhmm(t0)}–{P.a_hhmm(t0 + 30)}", "lambda_boleteria": lam_b,
                        "rho_formula": teo["rho"], "Lq_MM2": teo["Lq"], "Lq_MG2": allen_cunneen(teo)["Lq"],
                        "Lq_simulado": lq_sim, "Lq_simulado_ic95": ic})
    S.guardar_csv(bloques, "comparacion_formulas_bloques.csv")

    print(f"Boletería: s = {S_BOL}, servicio medio {MEDIA_SERVICIO:.2f} min (μ = {MU:.3f}/min, CV² = {CV2_SERVICIO:.2f}), f = {f:.1%}")
    print(f"{'Método':40} {'λ':>6} {'ρ':>6} {'Lq':>7} {'Wq min':>7}")
    for x in filas:
        print(f"{x['metodo']:40} {x['lambda']:6.3f} {x['rho']:6.2f} {x['Lq']:7.2f} {x['Wq']:7.2f}")
    print(f"Simulación: Lq de la hora peak = {filas[-1]['Lq_peak']:.1f} ± {filas[-1]['Lq_peak_ic95']:.1f}")
    print("\nPor bloque de 30 min:")
    print(f"{'Bloque':13} {'λ bol':>6} {'ρ':>5} {'Lq M/M/2':>9} {'Lq M/G/2':>9} {'Lq simulado':>12}")
    for x in bloques:
        print(f"{x['bloque']:13} {x['lambda_boleteria']:6.3f} {x['rho_formula']:5.2f} {x['Lq_MM2']:9.2f} "
              f"{x['Lq_MG2']:9.2f} {x['Lq_simulado']:8.2f} ±{x['Lq_simulado_ic95']:.1f}")


if __name__ == "__main__":
    main()
