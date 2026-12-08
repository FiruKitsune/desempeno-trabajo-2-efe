"""Prototipo de validación del diseño (NO es la simulación final).

Red de 3 nodos de la Estación Alameda, servicio EFE Tren Nos, punta tarde.
Unidades de tiempo: minutos.

  Nodo 1  Tótems de carga / boletería   s = 3   (sólo el ~10 % de los pasajeros)
  Nodo 2  Torniquetes de validación      s = 4
  Nodo 3  Andén -> embarque al tren      s = 16 puertas, disponibles sólo
          durante la detención del tren (1 min cada 6 min) -> ciw.Schedule

Sirve para comprobar que los parámetros dan un sistema estable en el caso
base y que se satura al subir la carga (punto de partida de las pruebas de límite).
"""
import statistics as st

import ciw


def red(lam, p=0.10, totems=3, torn=4, headway=6.0, dwell=1.0, puertas=16):
    tren = ciw.Schedule(numbers_of_servers=[puertas, 0], shift_end_dates=[dwell, headway])
    return ciw.create_network(
        arrival_distributions=[
            ciw.dists.Exponential(lam * p),        # llegan y van a cargar la tarjeta
            ciw.dists.Exponential(lam * (1 - p)),  # llegan con saldo, directo al torniquete
            None,
        ],
        service_distributions=[
            ciw.dists.Triangular(0.25, 0.45, 1.0),  # carga: 15 s a 60 s, moda 27 s
            ciw.dists.Triangular(0.03, 0.05, 0.12),  # validación: 2 s a 7 s, moda 3 s
            ciw.dists.Uniform(0.02, 0.04),           # subir al tren por una puerta: 1-2,4 s
        ],
        routing=[[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [0.0, 0.0, 0.0]],
        number_of_servers=[totems, torn, tren],
    )


if __name__ == "__main__":
    print("lambda (pax/min) | Wq tótems | Wq torniquetes | Wq andén   [min]")
    for lam in [30, 40, 45, 50, 55, 60, 70]:
        ciw.seed(1)
        q = ciw.Simulation(red(lam))
        q.simulate_until_max_time(240)
        recs = [r for r in q.get_all_records() if 60 < r.arrival_date < 180]  # warm-up 60 min
        wq = []
        for n in (1, 2, 3):
            w = [r.waiting_time for r in recs if r.node == n]
            wq.append(round(st.mean(w), 2) if w else None)
        print(f"{lam:>16} | {wq[0]:>9} | {wq[1]:>14} | {wq[2]:>8}")
