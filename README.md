# Simulación de colas en Estación Alameda (EFE Central): Tren Nos y Alameda–Rancagua

Trabajo 2 de **INFB8091 Desempeño de Sistemas** (UTEM). Simulación de eventos discretos con
[CIW 3.2.7](https://github.com/CiwPython/Ciw) de la punta tarde de un día hábil en Estación Alameda: boletería,
torniquetes y andenes de los servicios **Tren Nos** y **Alameda–Rancagua**, con pruebas de carga, cinco mejoras,
comparación con fórmulas de colas y evaluación económica.

---

## 1. Problema

En la tarde de un día hábil, quienes salen de Alameda hacia el sur hacen fila en la **boletería** (solo Rancagua),
pasan por los **torniquetes** y esperan en el **andén** a que el tren abra sus puertas. El servicio a Rancagua tiene
un itinerario irregular (intervalos de 5 a 40 min) y las puertas abren a horas variables, así que la espera depende
mucho de a qué hora llega cada persona. El Tren Nos sale cada 6 min.

**Pregunta:** ¿cuántas boleterías abrir, cuánto conviene empujar el pago con tarjeta bancaria y si conviene una
salida extra a las 19:20 para que la espera sea aceptable y el servicio mantenga margen, hoy y con 20 % más de
demanda?

Alcance: lunes a viernes, 17:00–21:20 (17:00–17:30 es calentamiento, llegadas hasta 20:30, se simula hasta que
sale el último tren que lleva a esos pasajeros). La economía usa el día hábil completo del servicio Rancagua.

---

## 2. Instalación y ejecución

Requiere Python ≥ 3.10 (probado con 3.15.2 en Windows 11).

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python src/ejecutar_todo.py     # regenera TODOS los CSV y gráficos de resultados/
```

`ejecutar_todo.py` corre en orden: validación M/M/3 → calibración → caso base → comparación con fórmulas →
escenarios → pruebas de carga → economía → gráficos. Las semillas son fijas (réplica *r* usa semilla *r* + 1 y
cada tren tiene su propia semilla), así que **dos corridas dan exactamente los mismos números**. Al final escribe
`resultados/ejecucion.txt` con versiones y tiempos. En un equipo de 12 núcleos tarda **≈ 6 min** (ver
`ejecucion.txt`); las réplicas corren en paralelo (`SIM_PROCESOS=1` fuerza una sola).

Cada paso también se puede correr suelto, por ejemplo `python src/caso_base.py` o `python src/graficos.py`.

---

## 3. Estructura del repositorio

```
trabajo-2-efe/
├── README.md                      este archivo
├── PLAN.md                        plan del trabajo, decisiones de diseño y cuentas
├── requirements.txt               ciw==3.2.7, numpy, matplotlib
├── src/
│   ├── parametros.py              todos los parámetros con su origen [P]/[A]/[O]/[S]/[C]
│   ├── modelo.py                  itinerarios, ventanas de puertas, Schedule de andenes, red CIW
│   ├── simulacion.py              réplicas en paralelo, métricas, asignación a trenes, IC 95 %, CSV
│   ├── validacion_mm3.py          M/M/3 en CIW vs Erlang C
│   ├── calibrar.py                calibración de la fracción f que pasa por boletería
│   ├── caso_base.py               30 réplicas de la situación actual
│   ├── comparacion_formulas.py    boletería: M/M/2 y M/G/2 vs simulación
│   ├── escenarios.py              Base y E1–E5, demanda ×1,0 y ×1,2 (30 réplicas)
│   ├── pruebas_carga.py           demanda ×0,8–×2,0 (10 réplicas por punto), límites de saturación
│   ├── economia.py                ingresos, costos, margen, costo de espera, sensibilidad
│   ├── graficos.py                figuras PNG con colores UTEM
│   └── ejecutar_todo.py           comando único de reproducción
├── resultados/                    CSV, PNG y ejecucion.txt (generados)
├── prompts/registro-prompts.md    registro del trabajo con el agente
└── enunciado/                     enunciado y rúbrica
```

---

## 4. Modelo

![Red de colas](resultados/01_red_colas.png)

**Red de 5 nodos y 4 clases de pasajero** (dos subredes independientes, porque los accesos, torniquetes y tarjetas
del Nos y de Rancagua están separados):

| Nodo | Servidores | Servicio |
|---|---|---|
| Boletería Rancagua | 2 (hay 4 instaladas) | Triangular(0,5; 1; 4) min por recarga |
| Torniquetes Rancagua | 10 | Triangular(1; 2; 5) s (tarjeta EFE), Triangular(2; 3; 7) s (bancaria) |
| Andén Rancagua | 6 puertas, solo con el tren abierto | Uniforme(1,2; 2,4) s por pasajero y puerta |
| Torniquetes Nos | 6 | Triangular(1; 2; 5) s (bip!) |
| Andén Nos | 8 puertas, 2 min antes de cada salida | Uniforme(1,2; 2,4) s |

Clases: **Recarga** (pasa por boletería, f = 4,0 % de Rancagua), **TarjetaEFE**, **Bancaria** (g = 10 %) y **Nos**.

- **Llegadas**: Poisson no homogéneas por bloques de 30 min (`PoissonIntervals`), con peak 18:30–19:30
  (pesos 0,7 · 0,9 · 1,1 · 1,4 · 1,4 · 1,0 · 0,7). λ media: Rancagua 25 pax/min, Nos 36,5 pax/min.
- **Trenes a Rancagua**: itinerario real de la app EFE (17:05 … 20:35, más el de 21:20). En cada réplica, cada tren
  llega al andén Triangular(2; 15; 25) min antes de salir, en una de **2 vías** (no puede llegar antes de que salga
  el tren de dos salidas atrás) y abre puertas después de U(2; 4) min de descenso y ventilación.
- **Andenes**: `ciw.Schedule` construido por réplica: las puertas atienden solo mientras está abierto el **próximo**
  tren en salir. El pasajero espera dentro del andén y se asigna al primer tren que sale con capacidad
  (717 Rancagua, 1.024 Nos doble); si no cabe, **queda abajo** y toma el siguiente.
- **Métricas**: λ, W, Wq, L, Lq (promedio en el tiempo), ρ (ocupado / disponible) por nodo, en la ventana
  17:30–20:30 y en la hora peak 18:30–19:30; tiempo total hasta la salida del tren por clase (media y p95);
  pasajeros por tren. 30 réplicas, IC 95 % con t de Student.

### Por qué no es un M/M/s

1. **La demanda cambia cada 30 min** (no hay λ constante) y en el peak la boletería recibe más de lo que atiende
   (λ_peak/(sμ) = 1,18): no existe estado estacionario, la fila crece y se vacía después.
2. **El servicio no es exponencial**: recarga triangular de 0,5–4 min (CV ≈ 0,5).
3. **Los andenes tienen servidores que aparecen y desaparecen** según un itinerario irregular y una ventana de puertas
   aleatoria; la "espera" en el andén la define el horario del tren, no un servidor ocupado.
4. **Capacidad finita por tren** con arrastre de pasajeros al siguiente: no tiene fórmula cerrada.
5. Interesa el **tiempo total hasta la salida** y el **p95**, no solo promedios estacionarios.

La comparación numérica está en la sección 7.2.

---

## 5. Parámetros y su origen

[P] fuente pública · [A] app oficial EFE · [O] observado por un integrante que viaja a diario · [S] supuesto del
grupo (se sensibiliza) · [C] calculado o calibrado. Detalle y cuentas en `PLAN.md` (secciones 2 y 4) y en
`src/parametros.py`.

| Parámetro | Valor | Origen |
|---|---|---|
| Demanda Rancagua | 30.000 pax/día (récord 30.670, abr-2026; 29.070 jul-2025) | [P] |
| Pasajeros Rancagua en la punta (17:30–20:30, desde Alameda) | 4.500 → λ media 25 pax/min | [C] |
| Pasajeros Nos en la punta | ≈ 6.570 → λ media 36,5 pax/min | [P] + [C] |
| Perfil por bloques de 30 min | 0,7 · 0,9 · 1,1 · 1,4 · 1,4 · 1,0 · 0,7 | [S], peak coincide con [O] |
| Itinerario de salidas a Rancagua | 17:05, 17:30, 18:00, 18:20, 18:30, 18:45, 19:00, 19:40, 20:15, 20:35, 21:20 | [A] |
| Capacidad tren Rancagua | 717 (tren simple de 3 coches) | [P] + [O] |
| Capacidad tren Nos | 1.024 (2 × 512, doble) | [P] + [O] |
| Frecuencia Nos | cada 6 min | [P] |
| Vías Rancagua | 2 | [O] |
| Tren en el andén antes de salir | Triangular(2; 15; 25) min | [O] |
| Descenso y ventilación | U(2; 4) min | [O] |
| Boleterías atendiendo | 2 de 4 | [O] |
| Tiempo de recarga | Triangular(0,5; 1; 4) min | [O] |
| Fila observada en boletería | 5–20 personas en la tarde | [O] (meta de calibración) |
| Fracción que recarga *f* | **4,0 %** | [C] calibrada |
| Fracción con tarjeta bancaria *g* | 10 % | [S] |
| Torniquetes Rancagua / Nos | 10 / 6 | [O] / [S] |
| Validación en torniquete | Triangular 1–5 s (EFE, bip!), 2–7 s (bancaria) | [S] |
| Puertas por tren | 6 Rancagua, 8 Nos | [S] |
| Tarifas Rancagua por tramo (general alta/baja, estudiante, adulto mayor) | 1.230–3.300 | [A] |
| Mezcla de tipos y destinos | 67/20/8/5 % · 15/30/55 % | [S] |
| Tarifa efectiva Rancagua | $2.205 | [C] |
| Viajes al día y distancia | 56 viajes × 82 km | [A] + [P] |
| Costo por tren-km | $9.000 (energía, conductor, mantención) | [S], sensibilizado 5.000–16.000 |
| Personal | 24 boleteros $1,1 M/mes, 60 otros $1,2 M/mes | [S] |
| Valor del tiempo | $3.000/h | [S], MDSF *Precios Sociales 2025*, Tabla 2.1 |
| Comisión tarjeta bancaria | 1,5 % | [S] |

---

## 6. Validación

**M/M/3 en CIW contra Erlang C** (λ = 1,5; μ = 0,6; ρ = 0,833; 10 réplicas de 10.000 min,
`resultados/validacion_mm3.csv`):

| Indicador | Erlang C | CIW (± IC 95 %) | Error |
|---|---|---|---|
| ρ | 0,8333 | 0,8311 ± 0,0075 | −0,3 % |
| Wq (min) | 2,341 | 2,319 ± 0,172 | −0,9 % |
| W (min) | 4,008 | 3,982 ± 0,177 | −0,6 % |
| Lq | 3,511 | 3,478 ± 0,262 | −1,0 % |
| L | 6,011 | 5,971 ± 0,272 | −0,7 % |
| P(esperar) | 0,702 | 0,698 ± 0,014 | −0,7 % |

Todos los valores teóricos quedan dentro del IC 95 %: el simulador y la forma de medir están bien.

**Calibración** (`resultados/calibracion_fraccion_boleteria.csv`): se barrió *f* entre 3,0 % y 4,5 %; con
**f = 4,0 %** el Lq de la hora peak es ≈ 9,6 y el 87 % del tiempo la fila está entre 5 y 20 personas, como se observa.

---

## 7. Resultados

### 7.1 Caso base (30 réplicas)

![Caso base por estación](resultados/02_base_estaciones.png)

| Estación | λ (pax/min) | Wq (min) | Wq p95 | Lq | Lq peak | ρ | ρ peak |
|---|---|---|---|---|---|---|---|
| Boletería R (s = 2) | 1,00 | **7,2 ± 1,5** | 16,3 | 7,2 | **9,6 ± 1,8** | 0,89 | **0,98** |
| Torniquetes R (s = 10) | 25,0 | 0,00 | 0,00 | 0,0 | 0,0 | 0,12 | 0,15 |
| Andén R (espera del tren) | 25,0 | 7,8 ± 1,1 | 26,1 | 195 | 244 | 0,29 | 0,29 |
| Torniquetes N (s = 6) | 36,5 | 0,00 | 0,00 | 0,0 | 0,0 | 0,27 | 0,35 |
| Andén N | 36,5 | 1,6 | 3,7 | 57 | 75 | 0,41 | 0,52 |

Tiempo total hasta la salida del tren: Rancagua con recarga **30,6 min** (p95 60), Rancagua sin recarga 20,5
(p95 47), Nos 3,0 (p95 5,7).

![Pasajeros por tren](resultados/03_base_trenes.png)

**El tren de 19:40 recibe 1.205 pasajeros para 717 asientos y deja ≈ 488 abajo en el 100 % de las réplicas**
(es el que sigue al hueco de 40 min 19:00–19:40, justo en el peak). Esos pasajeros llenan el de 20:15, que a su vez
arrastra gente al de 20:35: en total **≈ 1.000 pasajeros (22 %) no suben a su primer tren**. Ningún tren Nos pasa
de ≈ 320 pasajeros.

### 7.2 ¿Se puede resolver con fórmulas? (boletería)

![Fórmulas vs simulación](resultados/06_comparacion_formulas.png)

| Método | λ | ρ | Lq | Wq (min) |
|---|---|---|---|---|
| M/M/2 con λ promedio | 1,00 | 0,92 | 9,6 | 9,6 |
| M/G/2 (Allen–Cunneen) con λ promedio | 1,00 | 0,92 | 5,7 | 5,7 |
| M/M/2 con λ del peak | 1,29 | **1,18** | **∞** | **∞** |
| Simulación CIW (30 réplicas) | 1,00 | 0,89 | 7,2 ± 1,6 | 7,2 ± 1,5 |

Con λ promedio la fórmula da un número que depende de cuál se elija (M/M/2 sobrestima porque supone servicio
exponencial; M/G/2 subestima porque ignora el peak). Con λ del peak la fórmula **no tiene solución** (ρ > 1),
pero la fila real no es infinita: crece durante una hora y se vacía cuando baja la demanda. Por bloque de 30 min,
M/M/2 da ∞ en 18:30 y 19:00 y 0,6 en 20:00, mientras la simulación da 6,5 · 12,8 · 7,7: **la fila va atrasada
respecto de la demanda** (efecto transitorio), algo que ninguna fórmula estacionaria captura.

### 7.3 Pruebas de carga y límite máximo

Demanda ×0,8 a ×2,0 (paso 0,1), 10 réplicas por punto, sobre λ de Rancagua y del Nos a la vez.

**Criterio de saturación** (`src/pruebas_carga.py`):

| Componente | Satura si… | Por qué |
|---|---|---|
| Boletería | Wq > 10 min **o** Lq peak > 20 | Por sobre lo observado hoy (5–20 personas): la fila deja de ser "normal" y hace perder el tren |
| Torniquetes | Wq > 0,5 min **o** ρ peak ≥ 0,95 | Un torniquete no debería generar fila; con ρ ≥ 0,95 cualquier ráfaga la forma |
| Trenes | ≥ 1 % de los pasajeros del servicio queda abajo | Dejar gente en el andén es una falla de servicio aunque sea poca |

El **límite** es el mayor multiplicador de la grilla en que el componente no falla ni en ese punto ni en ninguno menor.

![Prueba de carga](resultados/04_prueba_carga.png)

| m | Wq bol. | ρ peak bol. | ρ peak torn. R | ρ peak torn. N | % abajo R | % abajo N | pax tren 19:40 |
|---|---|---|---|---|---|---|---|
| 0,8 | 2,2 | 0,89 | 0,12 | 0,28 | 9,0 | 0 | 956 |
| 1,0 | 6,4 | 0,99 | 0,15 | 0,35 | 21,6 | 0 | 1.191 |
| 1,1 | **13,2** | 1,00 | 0,16 | 0,39 | 29,5 | 0 | 1.314 |
| 1,2 | 19,8 | 1,00 | 0,18 | 0,42 | 34,5 | 0 | 1.417 |
| 1,5 | 41,8 | 1,00 | 0,22 | 0,53 | 44,8 | 0 | 1.755 |
| 2,0 | 68,6 | 1,00 | 0,29 | 0,70 | 90,2 | 0 | 2.342 |

**Límites (múltiplo de la demanda actual):**

| Escenario | Boletería R | Torniquetes R | Trenes Rancagua | Torniquetes N | Trenes Nos |
|---|---|---|---|---|---|
| Base | 1,0 | > 2,0 | **< 0,8** ← primero | > 2,0 | > 2,0 |
| E1 | > 2,0 | > 2,0 | **< 0,8** ← primero | > 2,0 | > 2,0 |
| E2 | > 2,0 | > 2,0 | **< 0,8** ← primero | > 2,0 | > 2,0 |
| E3 | **1,0** ← empate | > 2,0 | **1,0** ← empate | > 2,0 | > 2,0 |
| E4 | > 2,0 | > 2,0 | **1,1** ← primero | > 2,0 | > 2,0 |
| E5 | > 2,0 | > 2,0 | **1,0** ← primero | > 2,0 | > 2,0 |

![Límites por escenario](resultados/05_limites_escenarios.png)

**Lo primero que falla es el tren a Rancagua, y ya está saturado hoy**: incluso con 20 % menos de demanda el 19:40
deja gente abajo. La boletería llega a su límite justo en la demanda actual (×1,1 ya supera 10 min de espera). Los
torniquetes de ambos servicios y los trenes Nos aguantan más del doble de la demanda.

### 7.4 Escenarios de mejora (30 réplicas cada uno)

| Escenario | Cambio |
|---|---|
| E1 | **4 boleterías** en punta (2 boleteros extra media jornada) |
| E2 | **Tarjeta bancaria** en el torniquete: *f* 4 % → 2 % (la mitad de quienes recargan lo hace con tarjeta y ahora puede pagar directo) y *g* 10 % → 25 %; validación más lenta (2–7 s); comisión 1,5 % + campaña $10 M |
| E3 | **Salida extra a las 19:20** (tren simple de 717, viaje + regreso) |
| E4 | E1 + E3 |
| E5 | E2 + E3 |

![Escenarios](resultados/07_escenarios.png)

**Antes/después, demanda actual (×1,0):**

| Indicador | Base | E1 | E2 | E3 | E4 | E5 |
|---|---|---|---|---|---|---|
| W boletería (min) | 9,0 | 2,0 | 2,2 | 9,2 | 2,0 | 2,1 |
| Wq boletería (min) | 7,2 | **0,13** | 0,31 | 7,3 | **0,14** | 0,29 |
| Lq boletería | 7,2 | 0,14 | 0,16 | 7,4 | 0,14 | 0,15 |
| ρ peak boletería | 0,98 | 0,60 | 0,56 | 0,98 | 0,60 | 0,55 |
| ρ peak torniquetes R | 0,15 | 0,15 | 0,16 | 0,15 | 0,15 | 0,16 |
| Wq andén R (espera del tren) | 7,8 | 7,8 | 7,7 | 4,7 | 4,6 | 4,6 |
| Tiempo total con recarga (min) | 30,6 | 22,8 | 22,7 | 21,0 | **13,3** | 13,6 |
| Tiempo total Rancagua, media (min) | 21,0 | 20,7 | 20,3 | 12,0 | **11,6** | 11,6 |
| Tiempo total Rancagua, p95 (min) | 47,6 | 46,7 | 46,0 | 28,2 | **27,5** | 27,6 |
| Pasajeros que quedan abajo | 1.001 | 1.002 | 949 | 9 | **5** | 5 |
| Tiempo total Nos (min) | 3,0 | 3,0 | 3,0 | 3,0 | 3,0 | 3,0 |
| Límite de carga (primer componente) | < 0,8 | < 0,8 | < 0,8 | 1,0 | **1,1** | 1,0 |

**Antes/después, demanda ×1,2:**

| Indicador | Base | E1 | E2 | E3 | E4 | E5 |
|---|---|---|---|---|---|---|
| Wq boletería (min) | 18,7 | 0,20 | 0,58 | 18,6 | 0,20 | 0,59 |
| Lq boletería | 20,3 | 0,25 | 0,37 | 20,2 | 0,25 | 0,37 |
| ρ peak boletería | 1,00 | 0,71 | 0,70 | 1,00 | 0,71 | 0,70 |
| Tiempo total con recarga (min) | 49,5 | 28,7 | 29,2 | 34,8 | **14,5** | 14,9 |
| Tiempo total Rancagua, media (min) | 26,8 | 26,2 | 26,0 | 13,4 | 12,7 | 12,6 |
| Tiempo total Rancagua, p95 (min) | 62,3 | 58,8 | 58,5 | 30,0 | 28,2 | 28,1 |
| Pasajeros que quedan abajo | 1.879 | 1.891 | 1.886 | 247 | 270 | 259 |

**Cuellos de botella nuevos:** con E3/E4/E5 y demanda ×1,2 el problema se traslada a otros trenes: el de **18:00**
(≈ 742 para 717), el nuevo de **19:20** (≈ 775) y el de **20:15** (≈ 853, ≈ 136 abajo). Con E2 los torniquetes
de Rancagua suben apenas (ρ peak 0,16 → 0,19 con ×1,2) por la validación bancaria más lenta: no es cuello de
botella. Las mejoras de boletería (E1, E2) no cambian nada para quien no recarga: el 95 % de los pasajeros espera
por el tren, no por la boletería.

### 7.5 Economía

![Economía](resultados/08_economia.png)

Día hábil completo del servicio Rancagua (56 viajes de 82 km), millones de $ por día (`resultados/economia_escenarios.csv`):

| Escenario | Ingresos | Operación | Margen | Margen % | Horas-pasajero punta | Costo espera | **Costo total** | Δ costo total |
|---|---|---|---|---|---|---|---|---|
| Base | 66,15 | 45,03 | 21,12 | 31,9 % | 1.576 | 4,73 | 49,76 | — |
| E1 | 66,15 | 45,07 | 21,08 | 31,9 % | 1.555 | 4,67 | 49,73 | −0,03 |
| E2 | 66,15 | 45,22 | 20,93 | 31,6 % | 1.521 | 4,56 | 49,78 | +0,02 |
| E3 | 66,15 | 46,51 | 19,64 | 29,7 % | 899 | 2,70 | 49,20 | −0,56 |
| **E4** | 66,15 | 46,54 | 19,61 | 29,6 % | 874 | 2,62 | **49,16** | **−0,59** |
| E5 | 66,15 | 46,69 | 19,45 | 29,4 % | 871 | 2,61 | 49,31 | −0,45 |

- Operación = trenes (tren-km × $9.000) + boleteros + otro personal + equipos (amortización 10 años + 10 % de
  mantención) + comisión bancaria. Costos incrementales: E1 +$37 mil/día (2 boleteros media jornada), E2 +$189 mil/día
  (comisión sobre el 25 % de los viajes + campaña), E3 +$1,48 M/día (2 viajes × 82 km).
- Costo de espera = horas-pasajero en la punta (tiempo total hasta la salida × pasajeros) × $3.000/h.
- Con demanda ×1,2 (ingresos $79,4 M): Δ costo total E1 −0,13 · E2 0,00 · E3 −2,15 · **E4 −2,31** · E5 −2,15.
- **Sensibilidad al costo por tren-km**: el margen se anula con $13.600/tren-km en el caso base y con $13.100 en
  E3/E4/E5; con el supuesto de $9.000 hay holgura de ≈ 45 %.

---

## 8. Conclusiones y recomendación

1. **El cuello de botella principal es el itinerario, no la estación.** El hueco de 40 min entre las 19:00 y las
   19:40 en plena hora peak hace que el tren de 19:40 deje ≈ 490 personas abajo todos los días y ≈ 1.000 pasajeros
   no suban a su primer tren. Ya está saturado con la demanda actual (límite < ×0,8).
2. **La boletería está en su límite** (ρ peak 0,98; Wq 7 min, p95 16 min) y con 10 % más de demanda pasa de 10 min.
3. Torniquetes y Tren Nos tienen holgura de más del doble de la demanda actual.
4. **Recomendación: E4 (abrir las 4 boleterías en punta + salida extra a las 19:20).**
   - Es el de **menor costo total**: $49,16 M/día, $0,59 M/día menos que hoy (≈ $148 M al año en 250 días hábiles);
     con ×1,2, $2,31 M/día menos.
   - Baja el tiempo total medio de Rancagua de **21,0 a 11,6 min** (p95 de 47,6 a 27,5), el de quien recarga de
     30,6 a 13,3 min, y los pasajeros que quedan abajo de ≈ 1.001 a ≈ 5.
   - Sube el límite de carga de < ×0,8 a ×1,1.
   - Cuesta $1,51 M/día de operación (el margen baja de 31,9 % a 29,6 %, sigue positivo); el ahorro de espera
     ($2,11 M/día) lo paga. La parte de boletería cuesta solo $37 mil/día.
   - E5 (tarjeta bancaria en vez de boleteros) logra casi lo mismo en tiempos, pero la comisión lo hace más caro
     que E4. Es una alternativa si no hay personal disponible.
5. **Para el crecimiento de la demanda (×1,2)** E4 no basta: hay que reforzar también las salidas de 18:00 y 20:15
   (o usar tren doble en la punta), que pasan a ser los nuevos cuellos de botella.

---

## 9. Limitaciones

- La demanda por bloque, el reparto por estación y la mezcla de tarifas son **supuestos** [S] construidos desde
  cifras diarias públicas; no hay conteos por hora.
- La fracción que recarga (*f* = 4 %) es **calibrada** con una observación cualitativa de la fila (5–20 personas),
  no medida.
- Tiempos de validación, número de torniquetes del Nos y puertas por tren son supuestos sin cronometrar.
- No se modelan atrasos de salida ni cancelaciones, ni el abandono de la fila de boletería, ni que algunos
  pasajeros que ven el tren lleno prefieran otro medio.
- La ventana de puertas es independiente entre trenes salvo por las 2 vías.
- La economía usa costos supuestos (tren-km, sueldos, equipos) y evalúa el **margen operativo del servicio**, no
  la empresa (EFE recibe transferencias del Estado). Se asume que la salida de 19:20 no atrae demanda nueva
  (conservador).
- El costo de espera usa un valor del tiempo único y solo la punta tarde; la mañana se toma como despreciable.
- El tren Nos solo entra en la simulación y en el costo de espera; no se evalúa económicamente.

---

## 10. Fuentes

- 24horas.cl (2026). *Servicio Rancagua–Alameda alcanza cifra histórica de más de 30 mil pasajeros.*
  https://www.24horas.cl/servicio-rancagua-alameda-alcanza-cifra-historica-de-mas-de-30-mil
- CNN Chile (2025). *EFE récord: transportó más de 32 millones de pasajeros en el primer semestre de 2025.*
  https://www.cnnchile.com/pais/efe-record-transporto-mas-32-millones-pasajeros-primer-semestre-2025/
- Alstom (jul-2025). *Alstom y EFE firman contrato para mantener la alta confiabilidad del servicio Santiago–Nos.*
  https://www.alstom.com/es/press-releases-news/2025/7/alstom-y-efe-firman-contrato-para-mantener-la-alta-confiabilidad-del-servicio-santiago-nos
- Radio Agricultura (dic-2021). *Ministerio de Transportes y EFE presentaron los nuevos trenes del servicio Rancagua.*
  https://www.radioagricultura.cl/noticias/nacional/ministerio-de-transportes-y-efe-presentaron-los-nuevos-trenes-del-servicio-rancagua_20211215/
- EFE. Aplicación oficial EFE (itinerario y tarifas de lunes a viernes, consultados en 2026) y efe.cl.
- Ministerio de Desarrollo Social y Familia (2025). *Precios Sociales 2025*, Tabla 2.1 (valor social del tiempo).
- Palmer, G. I., Knight, V. A., Harper, P. R. y Hawa, A. L. *Ciw: An open-source discrete event simulation library.*
  Journal of Simulation, 13(1), 68–82, 2019. Código: https://github.com/CiwPython/Ciw (versión 3.2.7).
- Allen, A. O. (1990). *Probability, Statistics, and Queueing Theory*, 2.ª ed. Academic Press (aproximación de
  Allen–Cunneen para M/G/s).
