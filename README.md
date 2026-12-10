# Simulación de colas en Estación Alameda (EFE Central): Tren Nos y Alameda–Rancagua

Trabajo 2 de **INFB8091 Desempeño de Sistemas** (UTEM). Simulación de eventos discretos con
[CIW 3.2.7](https://github.com/CiwPython/Ciw) de la punta tarde de un día hábil en Estación Alameda: boletería,
torniquetes y andenes de los servicios **Tren Nos** y **Alameda–Rancagua**, con pruebas de carga, siete escenarios de mejora,
comparación con fórmulas de colas y evaluación económica.

**Integrantes:** Renato Moyano y Sebastián Ramírez.

**Presentación:** [`presentacion/Trabajo2_EFE_Alameda.pptx`](presentacion/Trabajo2_EFE_Alameda.pptx) (17 láminas,
identidad visual UTEM, notas del orador) · **Guion y preguntas de defensa:**
[`presentacion/guion-defensa.md`](presentacion/guion-defensa.md) · **Registro de prompts:**
[`prompts/registro-prompts.md`](prompts/registro-prompts.md)

---

## Dónde se cumple cada requisito

Cada requisito del enunciado (`enunciado/enunciado-trabajo-2.pdf`) y cada criterio de la rúbrica
(`enunciado/rubrica-trabajo-2.pdf`), con el lugar del repositorio donde se cumple.

| Criterio (pts) | Requisito | Dónde se cumple |
|---|---|---|
| 1. Modelado (20) | Proceso real y acotado | Sección 1; `PLAN.md` §1–2 (origen de cada dato: público, app EFE, observación) |
| | ≥ 2 colas en serie | Sección 4: boletería → torniquetes → andén (Rancagua) y torniquetes → andén (Nos); `01_red_colas.png` |
| | ≥ 1 cola con s ≥ 3 | Torniquetes Rancagua s = 10, torniquetes Nos s = 6, andenes con 6 y 8 puertas (sección 4; `src/parametros.py` §4) |
| | No resoluble con fórmulas simples | Sección 4 "Por qué no es un M/M/s"; sección 7.2 y `06_comparacion_formulas.png` (M/M/2 da ∞ en el peak) |
| | Viabilidad económica: ingresos cubren sueldos y operación con margen | Sección 7.5: margen de 31,9 % hoy y de 29,6 % con E4; `src/economia.py`, `economia_*.csv`, `08_economia.png` |
| 2. Parámetros y CIW (20) | Justificación de λ, μ, T, s y distribuciones | Sección 5 (cada parámetro con su origen); `src/parametros.py` (etiquetas [P]/[A]/[O]/[S]/[C]); `PLAN.md` §4; calibración de *f* (sección 6) |
| | Sensibilidad a los supuestos | Sección 7.6; `src/sensibilidad.py`, `sensibilidad_*.csv`, `09_sensibilidad.png` |
| | Simulación correcta en CIW | `src/modelo.py` y `src/simulacion.py`; validación M/M/3 contra Erlang C (sección 6, `validacion_mm3.csv`) |
| | W, L, Wq, Lq y ρ interpretados | Sección 7.1; `base_estaciones.csv`, `base_tiempo_total.csv`, `02_base_estaciones.png`, `03_base_trenes.png` |
| | Pruebas de carga y límites máximos | Sección 7.3; `src/pruebas_carga.py`, `carga_*.csv`, `04_prueba_carga.png`, `05_limites_escenarios.png` |
| 3. Mejoras (20) | Cuellos de botella | Secciones 7.1 y 7.3 (tren de 19:40 y boletería) y conclusión 1 de la sección 8 |
| | Mejoras concretas, operativas y económicas | Sección 7.4 (E1–E6b) y su costo en la sección 7.5 |
| | Re-simulación y comparación de escenarios | Sección 7.4 (antes/después con ×1,0 y ×1,2); `escenarios_*.csv`, `07_escenarios.png` |
| | Conclusiones accionables | Sección 8 (E4 hoy, E6a cuando la demanda pase de ×1,1) |
| 4. Entregables (10) | Repositorio limpio y 100 % reproducible | Secciones 2–3; `src/ejecutar_todo.py` (comando único, semillas fijas); `resultados/ejecucion.txt`; resultados idénticos en clones limpios |
| | Registro detallado de prompts | `prompts/registro-prompts.md` (prompts #1–#8: prompt, qué hizo el agente, errores, decisiones, archivos) |
| 5. Presentación (30) | Problema, decisiones de diseño, evidencia de cumplimiento, justificación de supuestos | [`presentacion/Trabajo2_EFE_Alameda.pptx`](presentacion/Trabajo2_EFE_Alameda.pptx) (17 láminas: problema 2; diseño 3–5; parámetros, CIW y calibración 6–9; resultados 10–15; supuestos 16; conclusiones 17). La evidencia de cumplimiento es esta tabla, y en la presentación cada requisito tiene su lámina. [`presentacion/guion-defensa.md`](presentacion/guion-defensa.md): guion por lámina y 29 preguntas con su respuesta y dato |
| | Exponen todos los integrantes, con identidad visual UTEM | Renato 8 láminas y Sebastián 9, ambos con partes técnicas (quién expone está en cada lámina y en el guion); colores, tipografía Calibri y logo según el Manual de Identidad Visual UTEM 2026 |

---

## 1. Problema

En la tarde de un día hábil, quienes salen de Alameda hacia el sur hacen fila en la **boletería** (solo Rancagua),
pasan por los **torniquetes** y esperan en el **andén** a que el tren abra sus puertas. El servicio a Rancagua tiene
un itinerario irregular (intervalos de 5 a 40 min) y las puertas abren a horas variables, así que la espera depende
mucho de a qué hora llega cada persona. El Tren Nos sale cada 6 min.

**Pregunta:** ¿cuántas boleterías abrir, cuánto conviene empujar el pago con tarjeta bancaria, si conviene una
salida extra a las 19:20 y qué capacidad adicional hace falta para que la espera sea aceptable y el servicio
mantenga margen, hoy y con 20 % más de demanda?

Alcance: lunes a viernes, 17:00–21:20 (17:00–17:30 es calentamiento, llegadas hasta 20:30, se simula hasta que
sale el último tren que lleva a esos pasajeros). La economía usa el día hábil completo del servicio Rancagua.

---

## 2. Instalación y ejecución

Requiere Python ≥ 3.10. Probado en Windows 11 con Python 3.15.2 y 3.12.10 (en clones limpios, con un entorno nuevo
y `requirements.txt`: los CSV y PNG salen idénticos byte a byte).

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python src/ejecutar_todo.py     # regenera TODOS los CSV y gráficos de resultados/
```

`ejecutar_todo.py` corre en orden: validación M/M/3 → calibración → caso base → comparación con fórmulas →
escenarios → pruebas de carga → economía → gráficos. Las semillas son fijas (réplica *r* usa semilla *r* + 1 y
cada tren tiene su propia semilla), así que **dos corridas dan exactamente los mismos números**. Al final escribe
`resultados/ejecucion.txt` con versiones y tiempos.

| Corrida | Réplicas | Tiempo (12 núcleos, Windows 11) |
|---|---|---|
| `python src/ejecutar_todo.py` | ≈ 2.100 | **≈ 9 min** con 11 procesos (por defecto) · ≈ 10 min con 6 |
| Sensibilidad (opcional): `python src/sensibilidad.py` | ≈ 6.500 | **≈ 25 min** con 6 procesos |

Las réplicas corren en paralelo con todos los núcleos menos uno. `SIM_PROCESOS=n` fija cuántos procesos usar
(`SIM_PROCESOS=1`: en serie) y da los mismos números; con la CPU al 100 % por mucho rato conviene bajar a 4–6. La
sensibilidad no corre por defecto. Para incluirla en el comando único se usa `SIM_SENSIBILIDAD=1` (PowerShell:
`$env:SIM_SENSIBILIDAD=1; python src/ejecutar_todo.py`). Si se corta, sigue desde la última variante terminada.

Cada paso también se puede correr suelto, por ejemplo `python src/caso_base.py` o `python src/graficos.py`.

---

## 3. Estructura del repositorio

```
trabajo-2-efe/
├── README.md                      este archivo
├── PLAN.md                        plan del trabajo, decisiones de diseño y cuentas
├── CLAUDE.md                      instrucciones para el agente (qué se registra como prompt)
├── requirements.txt               ciw==3.2.7, numpy==2.5.5, matplotlib==3.11.2
├── src/
│   ├── parametros.py              todos los parámetros con su origen [P]/[A]/[O]/[S]/[C]
│   ├── modelo.py                  itinerarios, ventanas de puertas, Schedule de andenes, red CIW
│   ├── simulacion.py              réplicas en paralelo, métricas, asignación a trenes, IC 95 %, CSV
│   ├── validacion_mm3.py          M/M/3 en CIW vs Erlang C
│   ├── calibrar.py                calibración de la fracción f que pasa por boletería
│   ├── caso_base.py               30 réplicas de la situación actual
│   ├── comparacion_formulas.py    boletería: M/M/2 y M/G/2 vs simulación
│   ├── escenarios.py              Base y E1–E6b, demanda ×1,0 y ×1,2 (30 réplicas)
│   ├── pruebas_carga.py           demanda ×0,5–×2,0 (10 réplicas por punto), límites de saturación
│   ├── economia.py                ingresos, costos, margen, costo de espera, sensibilidad al tren-km
│   ├── sensibilidad.py            un supuesto [S] a la vez (opcional, ~25 min)
│   ├── graficos.py                9 figuras PNG con colores UTEM
│   └── ejecutar_todo.py           comando único de reproducción
├── resultados/                    generados por src/ (no se editan a mano)
│   ├── 01_…09_*.png               gráficos de la presentación
│   ├── validacion_mm3.csv, calibracion_*.csv, base_*.csv, comparacion_formulas*.csv
│   ├── carga_*.csv, escenarios_*.csv, economia_*.csv, sensibilidad_*.csv
│   └── ejecucion.txt              versiones y tiempos de la última corrida completa
├── prompts/
│   ├── registro-prompts.md        registro del trabajo con el agente (prompt, qué hizo, errores, decisiones)
│   └── plan-prompts.md            prompts pendientes y estado según la rúbrica
├── docs/historial/                traspaso y prototipo de la v1 (ya no se usan; los cita el registro)
├── presentacion/                  Trabajo2_EFE_Alameda.pptx, guion-defensa.md y fuente/ (generador y logos)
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

Demanda ×0,5 a ×2,0 (paso 0,1), 10 réplicas por punto, sobre λ de Rancagua y del Nos a la vez. La grilla
partió en ×0,8 y se extendió hacia abajo porque el tren a Rancagua ya fallaba en ese punto.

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
| 0,5 | 0,3 | 0,53 | 0,08 | 0,18 | **0,0** | 0 | 601 |
| 0,6 | 0,6 | 0,68 | 0,09 | 0,21 | **0,3** | 0 | 715 |
| 0,7 | 1,1 | 0,78 | 0,11 | 0,24 | 4,0 | 0 | 842 |
| 0,8 | 2,2 | 0,89 | 0,12 | 0,28 | 9,0 | 0 | 956 |
| 1,0 | 6,4 | 0,99 | 0,15 | 0,35 | 21,6 | 0 | 1.191 |
| 1,1 | **13,2** | 1,00 | 0,16 | 0,39 | 29,5 | 0 | 1.314 |
| 1,2 | 19,8 | 1,00 | 0,18 | 0,42 | 34,5 | 0 | 1.417 |
| 1,5 | 41,8 | 1,00 | 0,22 | 0,53 | 44,8 | 0 | 1.755 |
| 2,0 | 68,6 | 1,00 | 0,29 | 0,70 | 90,2 | 0 | 2.342 |

**Límites (múltiplo de la demanda actual):**

| Escenario | Boletería R | Torniquetes R | Trenes Rancagua | Torniquetes N | Trenes Nos |
|---|---|---|---|---|---|
| Base | 1,0 | > 2,0 | **0,6** ← primero | > 2,0 | > 2,0 |
| E1 | > 2,0 | > 2,0 | **0,6** ← primero | > 2,0 | > 2,0 |
| E2 | > 2,0 | > 2,0 | **0,6** ← primero | > 2,0 | > 2,0 |
| E3 | **1,0** ← empate | > 2,0 | **1,0** ← empate | > 2,0 | > 2,0 |
| E4 | > 2,0 | > 2,0 | **1,1** ← primero | > 2,0 | > 2,0 |
| E5 | > 2,0 | > 2,0 | **1,0** ← primero | > 2,0 | > 2,0 |
| E6a | > 2,0 | > 2,0 | **1,3** ← primero | > 2,0 | > 2,0 |
| E6b | > 2,0 | > 2,0 | **1,3** ← primero | > 2,0 | > 2,0 |

![Límites por escenario](resultados/05_limites_escenarios.png)

**Límite del itinerario a Rancagua** (`resultados/carga_limite_trenes.csv`). Se interpola el % que queda abajo
entre el último punto de la grilla que cumple y el primero que falla para hallar dónde se cruza el 1 %. La demanda
actual es λ = 25,0 pax/min en promedio (17:30–20:30) y 32,3 pax/min en la hora peak.

| Escenario | Límite (× actual) | % de la demanda actual | λ media (pax/min) | λ peak (pax/min) | Cero pasajeros abajo hasta |
|---|---|---|---|---|---|
| Base (itinerario actual) | **0,62** | **62 %** | **15,5** | **20,0** | ×0,5 |
| E3 (+ 19:20) | 1,09 | 109 % | 27,3 | 35,3 | ×0,9 |
| E4 (E1 + E3) | 1,10 | 110 % | 27,5 | 35,5 | ×0,9 |
| E6a (E4 + dobles) | 1,39 | 139 % | 34,8 | 45,0 | ×1,2 |
| E6b (E4 + 3 salidas) | 1,38 | 138 % | 34,6 | 44,7 | ×1,2 |

**Lo primero que falla es el tren a Rancagua, y ya está saturado hoy.** El itinerario actual deja de dejar pasajeros
abajo recién con **15,5 pax/min de media (20,0 en el peak), el 62 % de la demanda actual**: con 38 % menos de
pasajeros. La causa es el tren de 19:40, que con ×0,6 ya recibe 715 pasajeros para 717 lugares. La boletería llega a
su límite justo en la demanda actual (×1,1 ya supera 10 min de espera). Los torniquetes de ambos servicios y los
trenes Nos aguantan más del doble de la demanda.

### 7.4 Escenarios de mejora (30 réplicas cada uno)

| Escenario | Cambio |
|---|---|
| E1 | **4 boleterías** en punta (2 boleteros extra media jornada) |
| E2 | **Tarjeta bancaria** en el torniquete: *f* 4 % → 2 % (la mitad de quienes recargan lo hace con tarjeta y ahora puede pagar directo) y *g* 10 % → 25 %; validación más lenta (2–7 s); comisión 1,5 % + campaña $10 M |
| E3 | **Salida extra a las 19:20** (tren simple de 717, viaje + regreso) |
| E4 | E1 + E3 |
| E5 | E2 + E3 |
| E6a | E4 + **unidad doble** (2 × 717 = 1.434 pax, 12 puertas) en las salidas de **18:00, 19:20 y 20:15** |
| E6b | E4 + **tres salidas simples adicionales**: **17:45, 19:10 y 20:00** |

E6 responde a la pregunta *qué hace falta para que con demanda ×1,2 ningún tren quede sobre su capacidad*. Con E4 y
×1,2 quedan sobre 717 las salidas de 18:00 (≈ 743), 19:20 (≈ 780) y 20:15 (≈ 852). Se probaron cinco variantes
(`PLAN.md`, sección 7). Doblar solo 19:20 y 20:15 no alcanza, porque el 18:00 sigue sobre 717 en el 93 % de las
réplicas. Las dos variantes de la tabla sí cumplen: con ×1,2, **ninguna de las 30 réplicas** tiene un tren sobre su
capacidad (el más cargado, el 19:40, llega a 713 como máximo).

![Escenarios](resultados/07_escenarios.png)

**Antes/después, demanda actual (×1,0):**

| Indicador | Base | E1 | E2 | E3 | E4 | E5 | E6a | E6b |
|---|---|---|---|---|---|---|---|---|
| W boletería (min) | 9,0 | 2,0 | 2,2 | 9,2 | 2,0 | 2,1 | 2,0 | 1,9 |
| Wq boletería (min) | 7,2 | **0,13** | 0,31 | 7,3 | **0,14** | 0,29 | 0,14 | 0,13 |
| Lq boletería | 7,2 | 0,14 | 0,16 | 7,4 | 0,14 | 0,15 | 0,14 | 0,13 |
| ρ peak boletería | 0,98 | 0,60 | 0,56 | 0,98 | 0,60 | 0,55 | 0,60 | 0,59 |
| ρ peak torniquetes R | 0,15 | 0,15 | 0,16 | 0,15 | 0,15 | 0,16 | 0,15 | 0,15 |
| Wq andén R (espera del tren) | 7,8 | 7,8 | 7,7 | 4,7 | 4,6 | 4,6 | 4,4 | **2,0** |
| Tiempo total con recarga (min) | 30,6 | 22,8 | 22,7 | 21,0 | 13,3 | 13,6 | 13,3 | **10,0** |
| Tiempo total Rancagua, media (min) | 21,0 | 20,7 | 20,3 | 12,0 | 11,6 | 11,6 | 11,6 | **8,3** |
| Tiempo total Rancagua, p95 (min) | 47,6 | 46,7 | 46,0 | 28,2 | 27,5 | 27,6 | 27,5 | **17,8** |
| Pasajeros que quedan abajo | 1.001 | 1.002 | 949 | 9 | 5 | 5 | **0** | **0** |
| Tiempo total Nos (min) | 3,0 | 3,0 | 3,0 | 3,0 | 3,0 | 3,0 | 3,0 | 3,0 |
| Límite de carga (primer componente) | 0,6 | 0,6 | 0,6 | 1,0 | 1,1 | 1,0 | **1,3** | **1,3** |

**Antes/después, demanda ×1,2:**

| Indicador | Base | E1 | E2 | E3 | E4 | E5 | E6a | E6b |
|---|---|---|---|---|---|---|---|---|
| Wq boletería (min) | 18,7 | 0,20 | 0,58 | 18,6 | 0,20 | 0,59 | 0,20 | 0,23 |
| Lq boletería | 20,3 | 0,25 | 0,37 | 20,2 | 0,25 | 0,37 | 0,26 | 0,29 |
| ρ peak boletería | 1,00 | 0,71 | 0,70 | 1,00 | 0,71 | 0,70 | 0,70 | 0,71 |
| Tiempo total con recarga (min) | 49,5 | 28,7 | 29,2 | 34,8 | 14,5 | 14,9 | 13,4 | **10,3** |
| Tiempo total Rancagua, media (min) | 26,8 | 26,2 | 26,0 | 13,4 | 12,7 | 12,6 | 11,6 | **8,3** |
| Tiempo total Rancagua, p95 (min) | 62,2 | 58,8 | 58,5 | 30,0 | 28,2 | 28,1 | 27,6 | **17,8** |
| Pasajeros que quedan abajo | 1.879 | 1.891 | 1.886 | 247 | 270 | 259 | **0** | **0** |
| Trenes sobre capacidad | 3 | 3 | 3 | 3 | 3 | 4 | **0** | **0** |

**Cuellos de botella nuevos:** con E3/E4/E5 y demanda ×1,2 el problema se traslada a otros trenes. Con E4: el de
**18:00** (≈ 743 para 717), el nuevo de **19:20** (≈ 780) y el de **20:15** (≈ 852, ≈ 135 abajo). Con E5 también el de
19:40 queda sobre 717 en el 10 % de las réplicas (por eso suma 4 trenes). E6a y E6b los resuelven; el
siguiente punto débil pasa a ser el **19:40** (≈ 667 de media, máximo 713), que falla primero en ×1,3. Con E2 los
torniquetes de Rancagua suben apenas (ρ peak 0,16 → 0,19 con ×1,2) por la validación bancaria más lenta: no es
cuello de botella. Las mejoras de boletería (E1, E2) no cambian nada para quien no recarga: el 95 % de los
pasajeros espera por el tren, no por la boletería.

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
| E6a | 66,15 | 50,08 | 16,06 | 24,3 % | 872 | 2,62 | 52,70 | +2,94 |
| E6b | 66,15 | 50,97 | 15,18 | 22,9 % | 625 | 1,88 | 52,85 | +3,09 |

Con demanda ×1,2 (ingresos $79,38 M/día):

| Escenario | Operación | Margen | Margen % | Costo espera | **Costo total** | Δ costo total |
|---|---|---|---|---|---|---|
| Base | 45,05 | 34,33 | 43,2 % | 7,25 | 52,30 | — |
| E3 | 46,53 | 32,85 | 41,4 % | 3,63 | 50,15 | −2,15 |
| **E4** | 46,56 | 32,82 | 41,3 % | 3,43 | **49,99** | **−2,31** |
| E5 | 46,74 | 32,63 | 41,1 % | 3,41 | 50,15 | −2,15 |
| E6a | 50,10 | 29,27 | 36,9 % | 3,15 | 53,25 | +0,95 |
| E6b | 50,99 | 28,39 | 35,8 % | 2,25 | 53,24 | +0,94 |

- Operación = trenes (tren-km × $9.000) + boleteros + otro personal + equipos (amortización 10 años + 10 % de
  mantención) + comisión bancaria.
- Costos incrementales por día:
  - E1: +$37 mil (2 boleteros media jornada).
  - E2: +$189 mil (comisión sobre el 25 % de los viajes, más la campaña).
  - E3: +$1,48 M (2 viajes × 82 km).
  - **E6a: +$3,54 M sobre E4.** Son 3 salidas dobles × 2 viajes de la unidad acoplada × 82 km × 80 % del costo por
    tren-km, porque no hace falta otro maquinista [S].
  - **E6b: +$4,43 M sobre E4** (3 salidas × 2 viajes × 82 km).
- Costo de espera = horas-pasajero en la punta (tiempo total hasta la salida × pasajeros) × $3.000/h.
- **E6 contra E4, con ×1,2:**
  - E6a suma $3,54 M/día de operación y ahorra $0,28 M/día de espera; E6b suma $4,43 M y ahorra $1,18 M.
  - Las dos quedan **≈ $3,25 M/día sobre E4** en costo total. Eso equivale a ≈ $12.000 por cada uno de los ≈ 270
    pasajeros diarios que E4 deja abajo, o ≈ $810 M al año.
  - El valor del tiempo ahorrado no paga la capacidad extra: E6 se justifica como **nivel de servicio** (nadie
    queda en el andén), no por costo total.
- **Sensibilidad al costo por tren-km** (punto en que el margen se anula):

  | Escenario | Margen = 0 con… |
  |---|---|
  | Base | $13.600/tren-km |
  | E4 | $13.100/tren-km |
  | E6a | $12.100/tren-km |
  | E6b | $11.900/tren-km |

  Con el supuesto de $9.000, la holgura es de ≈ 45 % en la base y de ≈ 33 % en E6b.
- **Sensibilidad a la tarifa efectiva** (la mezcla de tramos y tipos de pasajero es un supuesto [S]): el margen se
  anula con una tarifa de $1.501 hoy y de $1.551 con E4 (con ×1,0), o sea, la tarifa efectiva de $2.205 tendría que
  bajar un 32 % y un 30 %. Visto por la demanda, con $2.205 el servicio cubre su operación desde ≈ 20.400 pasajeros
  al día hoy y ≈ 21.100 con E4 (30 % menos que los 30.000 actuales). Es una cuenta directa con los costos de esta
  sección (operación / pasajeros), sin volver a simular.

### 7.6 Sensibilidad a los supuestos [S]

**Valor del tiempo (calculado con los resultados de la sección 7.5).** El costo total es lineal en el valor del
tiempo, así que se puede barrer sin volver a simular. Escenario de menor costo total según el valor del tiempo:

| Demanda | Hasta $1.720/h | $1.720–$2.170/h | **$2.170–$17.790/h** | Desde $17.790/h |
|---|---|---|---|---|
| ×1,0 | Base | E1 | **E4** | E6b |

| Demanda | Hasta $670/h | $670–$1.220/h | **$1.220–$11.270/h** | Desde $11.270/h |
|---|---|---|---|---|
| ×1,2 | Base | E1 | **E4** | E6b |

La recomendación (E4) se mantiene mientras el valor del tiempo sea **al menos $2.170/h**. Con el supuesto de
$3.000/h, el valor del tiempo tendría que bajar un 28 % para que cambie. Si el valor real fuera menor, la salida de las 19:20 no se pagaría solo con
el tiempo ahorrado y convendría E1 (abrir las 4 boleterías), aunque E1 sigue dejando ≈ 1.000 pasajeros abajo: E3/E4
se justificarían igual por capacidad.

**Resto de los supuestos (simulado).** `src/sensibilidad.py` mueve un supuesto a la vez, deja todo lo demás en su
valor actual y vuelve a simular Base, E3, E4, E5, E6a y E6b (×1,0 y ×1,2, 30 réplicas, mismos números aleatorios)
y el límite del tren a Rancagua de hoy y de E4 (10 réplicas por punto). Son 13 variantes y ≈ 6.500 réplicas: 25 min
con `SIM_PROCESOS=6`. E1 y E2 quedan fuera porque no tocan el itinerario y nunca compiten por el primer lugar.

| Supuesto (actual) | Nivel | Cuello principal | Límite tren hoy | Límite con E4 | Ahorro E4 vs hoy (M$/día) | Mejor hoy | Con ×1,2 |
|---|---|---|---|---|---|---|---|
| **Valores actuales** | — | Trenes Rancagua | **0,62** | **1,10** | **0,59** | **E4** | **E6a** |
| Tarjeta bancaria *g* (10 %) | 5 % | Trenes Rancagua | 0,62 | 1,08 | 0,61 | E4 | E6a |
| | 20 % | Trenes Rancagua | 0,62 | 1,06 | 0,55 | E4 | E6a |
| Validación en torniquete (1–5 s / 2–7 s) | −50 % | Trenes Rancagua | 0,62 | 1,10 | 0,59 | E4 | E6a |
| | +50 % | Trenes Rancagua | 0,62 | 1,10 | 0,59 | E4 | E6a |
| Torniquetes del Nos (6) | 4 | Trenes Rancagua | 0,62 | 1,10 | 0,59 | E4 | E6a |
| | 8 | Trenes Rancagua | 0,62 | 1,10 | 0,59 | E4 | E6a |
| Puertas por tren a Rancagua (6) | 4 | Trenes Rancagua | 0,62 | 1,10 | 0,59 | E4 | E6a |
| | 8 | Trenes Rancagua | 0,62 | 1,10 | 0,59 | E4 | E6a |
| Perfil de demanda (peak 1,29 × media) | más plano (1,11 ×) | Trenes Rancagua | **0,67** | **0,87** | 0,43 | E4 | E6a |
| | más marcado (1,57 ×) | Trenes Rancagua | **0,52** | **0,98** | 1,00 | E4 | E6a |
| Fracción que recarga *f* (4,0 %) | 3 % | Trenes Rancagua | 0,62 | 1,10 | 0,51 | **E3** | E6a |
| | 5 % | Trenes Rancagua | 0,62 | 1,10 | 0,68 | E4 | E6a |
| Valor del tiempo ($3.000/h) | $2.000/h | Trenes Rancagua | 0,62 | 1,10 | −0,11 | **E1** ¹ | E6a |
| | $5.000/h | Trenes Rancagua | 0,62 | 1,10 | 2,00 | E4 | E6a |

Límites en veces la demanda actual (≥ 1 % de los pasajeros queda abajo, interpolado). "Mejor hoy" = menor costo total
con ×1,0; "con ×1,2" = el de menor costo de operación entre los que dejan abajo menos del 1 % con ×1,2. Detalle en
`resultados/sensibilidad_resumen.csv`, `_detalle.csv` (cada escenario y nivel), `_limite.csv` (la grilla del límite) y
`_valor_tiempo.csv`; gráfico tornado en `resultados/09_sensibilidad.png`.

¹ La re-simulación de la sensibilidad no incluye E1 ni E2 (no tocan el itinerario). Entre los 6 escenarios
re-simulados, con $2.000/h el más barato es la situación actual (por eso el CSV dice `Base` y E4 "ahorra" −0,11 M$/día).
Pero E1 no depende del itinerario, y su costo total se calcula igual con los resultados de la sección 7.5: con
$2.000/h, **E1 cuesta menos que la situación actual**, como muestra la tabla del valor del tiempo de arriba
($1.720–$2.170/h). Por la misma razón, `sensibilidad_valor_tiempo.csv` pone el cruce de E4 en $2.160/h (contra la
base) y el umbral de esta sección es $2.170/h (contra E1).

![Sensibilidad](resultados/09_sensibilidad.png)

**Qué cambia con cada supuesto:**

1. **Cuello de botella principal: no cambia con ningún supuesto.** Siempre es el tren a Rancagua, con un índice de
   saturación (indicador / umbral) de 22 a 26 en el caso actual y de 5 a 13 en E4 con ×1,2; el segundo
   componente nunca pasa de 2,1. Lo que sí se mueve es el segundo lugar: la boletería pasa su umbral con *f* = 5 %
   (Wq 20,5 min) y con el peak más marcado (Wq 12,5 min). Con *f* = 3 % queda en 1,6 min y el segundo lugar pasa a
   ser los torniquetes del Nos, muy lejos del umbral.
2. **Límite del tren: solo lo mueve el perfil de demanda.**
   - Hoy queda entre 0,52 y 0,67 veces la demanda actual (0,62 con el perfil supuesto).
   - Con E4 queda entre 0,87 y 0,98 (1,10 con el perfil supuesto). La salida extra de las 19:20 está pensada para el
     peak actual: si la demanda se reparte distinto, se llenan otros trenes. Con el peak más plano, E4 deja abajo al
     3,3 % (≈ 150 personas) ya con la demanda actual; con el más marcado, al 1,6 % (≈ 70). E6a deja abajo a 0
     personas con los tres perfiles.
   - *g* baja el límite de E4 a 1,06–1,08, dentro de la tolerancia de ±0,05. Los otros supuestos no lo mueven.
3. **Ranking por costo total: el primer lugar solo cambia con *f* = 3 % (gana E3) y con un valor del tiempo de
   $2.000/h (gana E1, ver nota ¹).**
   Los otros "cambios" del CSV (`cambia_ranking`) son intercambios entre E3 y E5 o entre E6a y E6b, que con ×1,2
   están a menos de $0,15 M/día y casi empatados en la referencia (E3 y E5 a $50,15 M/día, E6a y E6b a $53,25 y
   $53,24).
4. **Recomendación:**
   - Con ×1,2, **E6a no cambia con ningún supuesto**. Incluso con el peak más marcado deja abajo solo al 0,46 %.
   - **Hoy, E4 se mantiene salvo en dos casos:**
     - Si recarga menos gente (*f* = 3 %), gana E3 (solo la salida de 19:20) por $0,02 M/día: la boletería ya no
       necesita los dos boleteros extra. El cruce está en *f* ≈ 3,4 % con ×1,0 y en ≈ 3,0 % con ×1,2. La parte
       central de la recomendación, la salida de las 19:20, no cambia.
     - Si el tiempo vale menos de $2.170/h, la salida extra no se paga con la espera ahorrada: gana E1 (solo abrir
       las 4 boleterías) y, bajo $1.720/h, dejar todo como está (ver tabla de arriba). Aun así, la salida de 19:20
       se justifica por capacidad: sin ella quedan ≈ 1.000 personas abajo cada día.

**Qué supuestos importan y cuáles no:**

| Importan | No importan (en el rango probado) |
|---|---|
| **Perfil de demanda:** mueve el límite del tren y si E4 alcanza con la demanda actual. Es el dato que más conviene medir. | Validación en torniquete (±50 %) |
| **Fracción que recarga *f*:** decide si E4 lleva boleteros extra (E4) o no (E3). | Torniquetes del Nos (4–8) |
| **Valor del tiempo:** decide si la salida de 19:20 se paga en costo total (umbral $2.170/h). | Puertas por tren a Rancagua (4–8) |
| | Tarjeta bancaria *g* (5–20 %): mueve el ahorro de E4 en ±$0,04 M/día |

---

## 8. Conclusiones y recomendación

1. **El cuello de botella principal es el itinerario, no la estación.**
   - El hueco de 40 min entre las 19:00 y las 19:40, en plena hora peak, hace que el tren de 19:40 deje ≈ 490
     personas abajo todos los días; en total ≈ 1.000 pasajeros no suben a su primer tren.
   - El itinerario actual solo funciona sin dejar gente abajo hasta **15,5 pax/min de media (20,0 en el peak), el
     62 % de la demanda actual**.
2. **La boletería está en su límite** (ρ peak 0,98; Wq 7 min, p95 16 min) y con 10 % más de demanda pasa de 10 min.
3. Torniquetes y Tren Nos tienen holgura de más del doble de la demanda actual.
4. **Recomendación hoy: E4 (abrir las 4 boleterías en punta + salida extra a las 19:20).**
   - Es el de **menor costo total**, tanto con la demanda actual como con ×1,2: $49,16 M/día, $0,59 M/día menos que
     hoy (≈ $148 M al año en 250 días hábiles); con ×1,2, $2,31 M/día menos.
   - Baja el tiempo total medio de Rancagua de **21,0 a 11,6 min** (p95 de 47,6 a 27,5), el de quien recarga de
     30,6 a 13,3 min, y los pasajeros que quedan abajo de ≈ 1.001 a ≈ 5.
   - Sube el límite del tren de 0,62 a **1,10 veces la demanda actual (27,5 pax/min de media, 35,5 en el peak)**.
   - Cuesta $1,51 M/día de operación (el margen baja de 31,9 % a 29,6 % y sigue positivo); el ahorro de espera
     ($2,11 M/día) lo paga. La parte de boletería cuesta solo $37 mil/día.
   - E5 (tarjeta bancaria en vez de boleteros) logra casi lo mismo en tiempos, pero la comisión lo hace más caro
     que E4. Es una alternativa si no hay personal disponible.
5. **Cuando la demanda pase de ×1,1** (≈ +10 %; al ritmo de +7,4 % anual, en algo más de un año), E4 empieza a dejar
   gente abajo en las salidas de 18:00, 19:20 y 20:15. Para que con ×1,2 nadie quede abajo hace falta **E6**:
   - **E6a (unidad doble en 18:00, 19:20 y 20:15)** es la opción recomendada para ese paso. Cuesta $3,54 M/día más
     que E4 y mantiene el margen en 36,9 % con ×1,2. Sube el límite a ×1,39 (34,8 pax/min de media) y no necesita
     nuevos surcos en la vía: usa las mismas salidas.
   - **E6b (salidas extra 17:45, 19:10 y 20:00)** tiene el mismo costo total que E6a con ×1,2 ($53,24 vs
     $53,25 M/día) y baja mucho más el tiempo de viaje (8,3 vs 11,6 min). Pero cuesta $0,88 M/día más de operación
     y exige tres surcos adicionales en la punta con solo 2 vías en Alameda. Conviene si EFE tiene capacidad de vía
     y maquinistas disponibles.
   - En costo total, E6 queda ≈ $3,25 M/día sobre E4: es una decisión de **nivel de servicio**, no de costo.
6. **Las conclusiones resisten los supuestos [S]** (sección 7.6). El cuello de botella (el tren a Rancagua) y E6a
   con ×1,2 no cambian con ningún supuesto. E4 hoy solo cambia si recarga menos del ≈ 3,4 % (gana E3: la misma
   salida de 19:20, sin boleteros extra) o si el tiempo vale menos de $2.170/h. El supuesto que más importa es el
   **perfil de demanda**: con un peak distinto al supuesto, E4 deja abajo entre 1,6 % y 3,3 % ya con la demanda
   actual, y E6a podría hacer falta antes. Conviene medirlo en terreno.

---

## 9. Limitaciones

- La demanda por bloque, el reparto por estación y la mezcla de tarifas son **supuestos** [S] construidos desde
  cifras diarias públicas; no hay conteos por hora. El reparto por bloque (perfil del peak) es el supuesto que más mueve el
  límite del tren (sección 7.6).
- La fracción que recarga (*f* = 4 %) es **calibrada** con una observación cualitativa de la fila (5–20 personas),
  no medida. Si fuera menor que ≈ 3,4 %, convendría E3 en vez de E4 (sección 7.6).
- Tiempos de validación, número de torniquetes del Nos y puertas por tren son supuestos sin cronometrar. La
  sensibilidad muestra que no cambian ninguna conclusión en los rangos probados (±50 %, 4–8 y 4–8).
- No se modelan atrasos de salida ni cancelaciones, ni el abandono de la fila de boletería, ni que algunos
  pasajeros que ven el tren lleno prefieran otro medio.
- La ventana de puertas es independiente entre trenes salvo por las 2 vías.
- La economía usa costos supuestos (tren-km, sueldos, equipos) y evalúa el **margen operativo del servicio**, no
  la empresa (EFE recibe transferencias del Estado). Se asume que las salidas nuevas no atraen demanda nueva
  (conservador).
- E6a supone que EFE tiene unidades de reserva para acoplar en la punta (no se cobra material rodante nuevo), que
  el andén admite trenes dobles y que la unidad acoplada cuesta el 80 % del tren-km. E6b supone que hay surcos
  disponibles para tres salidas más en la punta.
- El costo de espera usa un valor del tiempo único y solo la punta tarde; la mañana se toma como despreciable. La
  recomendación E4 requiere un valor del tiempo de al menos $2.170/h (sección 7.6).
- La sensibilidad (sección 7.6) mueve un supuesto a la vez y solo en dos niveles; no prueba combinaciones (por
  ejemplo, un peak más marcado junto con más gente que recarga). El perfil de demanda es el supuesto que más mueve
  los resultados y no hay conteos por hora para fijarlo.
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
