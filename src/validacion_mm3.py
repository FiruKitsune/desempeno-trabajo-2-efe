"""Validación del simulador: M/M/3 en CIW contra la fórmula de Erlang C (PLAN.md, sección 5.4).

Si CIW y nuestra forma de medir (promedios en el tiempo para L y Lq, tiempo ocupado para ρ, medias
por pasajero para W y Wq) están bien, los valores simulados deben coincidir con los teóricos dentro
del intervalo de confianza. Es la evidencia de que el simulador "mide bien" antes de usarlo en un
modelo que ya no tiene fórmula.

Caso: λ = 1,5 pax/min, μ = 0,6 pax/min por servidor (atención media 1,67 min), s = 3 → ρ = 0,833.
Es parecido en escala a una boletería cargada. 10 réplicas de 10.000 min con 1.000 min de calentamiento.

Salida: resultados/validacion_mm3.csv
"""
import math

import ciw
import numpy as np

import simulacion as S

LAMBDA, MU, S_SERV = 1.5, 0.6, 3
HORIZONTE, CALENTAMIENTO, REPLICAS = 10_000.0, 1_000.0, 10


def erlang_c(lam, mu, s):
    """Indicadores teóricos de un M/M/s (fórmulas del ramo)."""
    a = lam / mu                      # carga ofrecida (erlangs)
    rho = a / s                       # utilización por servidor
    cola = a ** s / math.factorial(s) / (1 - rho)
    p_espera = cola / (sum(a ** k / math.factorial(k) for k in range(s)) + cola)   # C(s, a)
    lq = p_espera * rho / (1 - rho)
    wq = lq / lam
    w = wq + 1 / mu
    return {"rho": rho, "Wq": wq, "W": w, "Lq": lq, "L": lam * w, "P(espera)": p_espera}


def simular_mm3(semilla):
    ciw.seed(semilla)
    red = ciw.create_network(arrival_distributions=[ciw.dists.Exponential(LAMBDA)],
                             service_distributions=[ciw.dists.Exponential(MU)],
                             number_of_servers=[S_SERV])
    sim = ciw.Simulation(red)
    sim.simulate_until_max_time(HORIZONTE)
    regs = sim.get_all_records()
    a, b = CALENTAMIENTO, HORIZONTE
    llegada = np.array([r.arrival_date for r in regs])
    inicio = np.array([r.service_start_date for r in regs])
    fin = np.array([r.exit_date for r in regs])
    medidos = [r for r in regs if r.arrival_date >= a]
    ocupado = S.promedio_temporal(inicio, fin, a, b) * (b - a)
    return {
        "rho": ocupado / (S_SERV * (b - a)),
        "Wq": float(np.mean([r.waiting_time for r in medidos])),
        "W": float(np.mean([r.exit_date - r.arrival_date for r in medidos])),
        "Lq": S.promedio_temporal(llegada, inicio, a, b),
        "L": S.promedio_temporal(llegada, fin, a, b),
        "P(espera)": float(np.mean([r.waiting_time > 0 for r in medidos])),
    }


def main():
    teorico = erlang_c(LAMBDA, MU, S_SERV)
    reps = [simular_mm3(semilla) for semilla in range(1, REPLICAS + 1)]
    filas = []
    for k, valor_teorico in teorico.items():
        media, ic = S.media_ic([r[k] for r in reps])
        filas.append({"indicador": k, "teorico_erlang_c": valor_teorico, "simulado_ciw": media,
                      "ic95": ic, "error_relativo_porc": 100 * (media - valor_teorico) / valor_teorico,
                      "teorico_dentro_del_ic95": abs(media - valor_teorico) <= ic})
    ruta = S.guardar_csv(filas, "validacion_mm3.csv")

    print(f"M/M/3 con λ = {LAMBDA}, μ = {MU}, s = {S_SERV} · {REPLICAS} réplicas de {HORIZONTE:,.0f} min")
    print(f"{'Indicador':10} {'Erlang C':>9} {'CIW':>9} {'± IC95':>8} {'Error %':>8}  ¿Dentro del IC?")
    for f in filas:
        print(f"{f['indicador']:10} {f['teorico_erlang_c']:9.4f} {f['simulado_ciw']:9.4f} {f['ic95']:8.4f} "
              f"{f['error_relativo_porc']:8.2f}  {'sí' if f['teorico_dentro_del_ic95'] else 'no'}")
    print("Guardado en", ruta)


if __name__ == "__main__":
    main()
