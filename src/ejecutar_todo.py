"""Regenera TODOS los resultados del trabajo con un solo comando (semillas fijas → mismos números).

Uso (desde la raíz del repositorio):
    python src/ejecutar_todo.py

Pasos, en orden:
    1. validacion_mm3        M/M/3 en CIW vs Erlang C
    2. calibrar              fracción que recarga en boletería (verifica f = 4,0 %)
    3. caso_base             30 réplicas del caso base
    4. comparacion_formulas  boletería: M/M/2 vs simulación
    5. escenarios            base y E1–E5, demanda ×1,0 y ×1,2 (30 réplicas)
    6. pruebas_carga         demanda ×0,8 a ×2,0 en todos los escenarios (10 réplicas por punto)
    7. economia              margen, costo de espera, costo total y sensibilidad al costo por tren-km
    8. sensibilidad          un supuesto [S] a la vez (OPCIONAL, ver abajo)
    9. graficos              PNG para la presentación

La sensibilidad es la parte más pesada (≈ 4.000 réplicas, ~15 min con 11 procesos y la CPU al 100 %), así que
no corre por defecto. Para incluirla:  SIM_SENSIBILIDAD=1 python src/ejecutar_todo.py  (PowerShell:
$env:SIM_SENSIBILIDAD=1). También se puede correr sola: python src/sensibilidad.py. En un equipo que se
calienta conviene bajar los procesos, por ejemplo SIM_PROCESOS=4 (mismos números, solo demora más).

Las réplicas corren en paralelo (todos los núcleos menos uno). SIM_PROCESOS=1 obliga a correr en serie
(da los mismos números, solo demora más). Al final escribe resultados/ejecucion.txt con los tiempos.
"""
import os
import platform
import sys
import time

import ciw
import numpy as np

import calibrar
import caso_base
import comparacion_formulas
import economia
import escenarios
import graficos
import pruebas_carga
import sensibilidad
import simulacion as S
import validacion_mm3

PASOS = [("Validación M/M/3", validacion_mm3.main), ("Calibración de la boletería", calibrar.main),
         ("Caso base", caso_base.main), ("Comparación con fórmulas", comparacion_formulas.main),
         ("Escenarios de mejora", escenarios.main), ("Pruebas de carga", pruebas_carga.main),
         ("Economía", economia.main)]
if os.environ.get("SIM_SENSIBILIDAD") == "1":
    PASOS.append(("Sensibilidad de supuestos", sensibilidad.main))
PASOS.append(("Gráficos", graficos.main))


def main():
    inicio = time.time()
    tiempos = []
    for nombre, paso in PASOS:
        print(f"\n{'=' * 78}\n{nombre}\n{'=' * 78}")
        t0 = time.time()
        paso()
        tiempos.append((nombre, time.time() - t0))
    total = time.time() - inicio

    lineas = [f"Ejecución completa: {time.strftime('%Y-%m-%d %H:%M')}",
              f"Python {platform.python_version()} · CIW {ciw.__version__} · numpy {np.__version__} · "
              f"{platform.system()} · procesos en paralelo: {S.PROCESOS}", ""]
    lineas += [f"{nombre:32} {seg:7.1f} s" for nombre, seg in tiempos]
    lineas += [f"{'TOTAL':32} {total:7.1f} s ({total / 60:.1f} min)"]
    with open(f"{S.RESULTADOS}/ejecucion.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print("\n" + "\n".join(lineas))


if __name__ == "__main__":
    sys.exit(main())
