# Plan — Trabajo 2 INFB8091: simulación de colas en Estación Alameda (EFE Central)

Servicios: **Tren Nos** y **tren Alameda–Rancagua**, ambos con salida desde Estación Alameda.
Fechas: el enunciado fijaba entrega el jue 3-dic-2026; hoy es 8-dic → **confirmar fecha vigente con el profesor**.

> Versión 2 del plan (prompt #2, 8-dic-2026). Reemplaza el diseño de la versión 1 (tótems → torniquetes → andén,
> solo Tren Nos, λ = 45 pax/min). En la sección 0 está qué cambió y por qué.

---

## 0. Cambios de diseño respecto de la versión 1 y su justificación

| # | Cambio | Por qué |
|---|---|---|
| 1 | Se agrega el **tren Alameda–Rancagua** al Tren Nos | Es donde se forman las filas reales (boletería) y donde el itinerario es irregular. El Tren Nos solo, con trenes cada 6 min y pago con bip!, casi no tiene cola: el modelo quedaba “cercano a fórmulas estándar” (rúbrica 1, nivel Suficiente). |
| 2 | Alcance: **día hábil**, simulación de la **punta tarde 17:30–20:30** (calentamiento 17:00–17:30) | Los fines de semana tienen otros horarios. Las filas se forman en la tarde; en la mañana casi no hay (observado). La economía sí usa el día completo. |
| 3 | Llegadas **Poisson no homogéneas por bloques de 30 min** (`PoissonIntervals`), peak 18:30–19:30 | La demanda no es constante en 3 h. Una λ fija subestima la fila del peak y sobrestima la de los bordes. |
| 4 | **Accesos separados** Nos / Rancagua (dos subredes) | Observado: torniquetes, tarjetas y andenes distintos. Mezclarlos inventaría una cola compartida que no existe. |
| 5 | “Tótems” → **boleterías con persona** (s = 2 de 4 instaladas) | Observado: no hay tótems automáticos; se recarga con un boletero, en efectivo o con tarjeta. |
| 6 | La fracción que pasa por boletería se **calibra** con la fila observada (Lq 5–20 en el peak) | No hay dato público de cuántos recargan. Se infiere el valor que reproduce lo que se ve en la estación (calibración inversa). Reemplaza el 10 % supuesto de la v1. |
| 7 | Trenes a Rancagua con **itinerario real** (app EFE) y **ventana de puertas aleatoria por tren** | Intervalos irregulares de 10–40 min y atrasos frecuentes (observado). El hueco de 40 min (19:00–19:40) cae justo en el peak: es la causa principal de la espera. |
| 8 | Se mide el **tiempo total hasta la salida del tren**, no solo hasta subir | Un pasajero que sube 15 min antes sigue esperando dentro del tren; ese tiempo también es costo para él. |
| 9 | λ estimada desde **cifras públicas de demanda** con la cuenta explícita, más chequeo de capacidad por tren | Rúbrica 2: “justifica rigurosamente λ”. La v1 tenía un λ sin cuenta. |
| 10 | **Economía de día hábil completo** del servicio Rancagua (28 salidas por sentido) con tarifas reales por tipo de pasajero y tramo | Rúbrica 1: “ingresos cubren sueldos, operación y dejan margen”. La v1 usaba una tarifa única de $800 sin desglose. |
| 11 | Mejoras nuevas: **4 boleterías**, **tarjeta bancaria**, **salida 19:20**, combinaciones, todo también con **demanda ×1,2** | Atacan los dos cuellos de botella que aparecen en este diseño (boletería y hueco de itinerario) y prueban si siguen sirviendo con el crecimiento de demanda que muestran las cifras. |

---

## 1. Problema y alcance

En la tarde de un día hábil, los pasajeros que salen de Estación Alameda hacia el sur hacen fila en la boletería
(solo Rancagua), en los torniquetes y en el andén esperando que el tren abra sus puertas. En el servicio a
Rancagua el itinerario es irregular y las puertas abren a horas variables, así que la espera depende mucho de a
qué hora llega cada persona.

**Pregunta:** ¿cuántas boleterías abrir, cuánto conviene empujar el pago con tarjeta bancaria y si conviene una
salida extra a las 19:20 para que la espera total sea aceptable y el servicio mantenga margen positivo, hoy y
con 20 % más de demanda?

| Dimensión | Dentro del alcance | Fuera del alcance |
|---|---|---|
| Días | Lunes a viernes | Sábado, domingo y festivos (otros horarios) |
| Horario (colas) | 17:00–20:30 (17:00–17:30 es calentamiento) | Mañana: casi no hay fila (observado) |
| Horario (economía) | Día hábil completo, itinerario de la app EFE | — |
| Sentido | Salidas desde Alameda (sur) | Llegadas a Alameda: solo se usan para razonar sobre la ventana de puertas |
| Servicios | Tren Nos y Alameda–Rancagua | Otros servicios de EFE Central |

---

## 2. Origen de cada dato

Etiquetas usadas en todo el plan:

- **[P] Fuente pública**: prensa, comunicados de EFE o Alstom, memorias. Se cita el enlace.
- **[A] App oficial de EFE**: itinerario y tarifas consultados en la app (lunes a viernes).
- **[O] Observación directa** de un integrante del grupo que viaja a diario entre Rancagua y Alameda.
- **[S] Supuesto declarado** del grupo: sin fuente; se sensibiliza y se defiende.
- **[C] Calculado o calibrado** a partir de los anteriores (la cuenta está en este plan).

| Dato | Valor | Origen | Fuente / nota |
|---|---|---|---|
| Récord Rancagua–Alameda | 30.670 pax/día (6-abr-2026) | [P] | [24horas.cl](https://www.24horas.cl/servicio-rancagua-alameda-alcanza-cifra-historica-de-mas-de-30-mil) |
| Demanda Rancagua jul-2025 | 29.070 pax/día | [P] | Registrar el enlace de la nota de prensa |
| Pasajeros EFE Central, 1er sem. 2025 | 14,47 M | [P] | [CNN Chile](https://www.cnnchile.com/pais/efe-record-transporto-mas-32-millones-pasajeros-primer-semestre-2025/) |
| Frecuencia Tren Nos en punta | cada 6 min | [P] | efe.cl (fuente EFE) |
| Capacidad tren Nos (X'Trapolis Modular, 2 coches) | 512 pax | [P] | [Alstom, jul-2025](https://www.alstom.com/es/press-releases-news/2025/7/alstom-y-efe-firman-contrato-para-mantener-la-alta-confiabilidad-del-servicio-santiago-nos) |
| Capacidad tren Rancagua (flota nueva) | 717 pax por unidad | [P] | [Radio Agricultura](https://www.radioagricultura.cl/noticias/nacional/ministerio-de-transportes-y-efe-presentaron-los-nuevos-trenes-del-servicio-rancagua_20211215/); flota mixta (los X'Trapolis antiguos son de 376) → confirmar composición en punta [O] |
| Distancia Alameda–Rancagua | ~82 km | [P] | |
| Salidas a Rancagua y tramo horario | 17:05 … 20:35 (sección 4.7) | [A] | |
| Llegadas desde Rancagua 18:00–20:50 | 5 trenes | [A] | |
| Itinerario del día completo | 28 salidas por sentido | [A] | |
| Tarifas Rancagua (general, estudiante, adulto mayor, tramos) | sección 8.1 | [A] | |
| Tarifa Nos punta bip! / estudiante | $895 / $260 | [A] | efe.cl / app |
| Accesos, torniquetes y tarjetas separados Nos / Rancagua | — | [O] | |
| Medios de pago Rancagua (tarjeta propia, especiales, bancaria desde may-2026) | — | [O] | |
| Boleterías con persona: 4 instaladas, 2 atendiendo | s = 2 | [O] | |
| Fila de boletería en la tarde | 5–20 personas; mañana casi nada | [O] | Se usa como meta de calibración |
| Tiempo de recarga | < 5 min; efectivo más rápido que tarjeta | [O] | → Triangular(0,5; 1; 4) min |
| Torniquetes Rancagua | ~10 | [O] | aproximado |
| Ventana de puertas abiertas Rancagua | 15–20 min normal; a veces casi a la hora | [O] | → Triangular(2; 15; 25) min |
| Puertas Nos abiertas antes de salir | ~2 min | [O]/[S] | |
| Torniquetes Nos | 6 | [S] | No se encontró cifra pública; **contar en terreno** |
| Tiempo de validación | Triangular de 1–7 s | [S] | Idealmente cronometrar 20–30 pasadas [O] |
| Perfil de demanda por bloque de 30 min | sección 4.3 | [S] | Peak 18:30–19:30 coincide con lo observado |
| Reparto de demanda (sentido, estación, horario) | sección 4.2 | [S] | Se sensibiliza |
| Mezcla por tipo de pasajero y destino | sección 8.1 | [S] | Se sensibiliza |
| Costo por tren-km, sueldos, equipos | sección 8.3 | [S] | Se muestra el punto de equilibrio |
| Valor del tiempo | ~$3.000/h | [P] por verificar | Informe de Precios Sociales del Ministerio de Desarrollo Social y Familia (no se encontró la cifra 2025 en la búsqueda: buscarla en el informe) |
| λ por bloque y por servicio | sección 4.2–4.3 | [C] | |
| Fracción que pasa por boletería *f* | ~3 % | [C] | Calibrada (sección 4.5) |
| Tarifa efectiva promedio | Rancagua ≈ $2.185; Nos ≈ $768 | [C] | Sección 8.1 |

---

## 3. Modelo: red de colas

```
RANCAGUA (clase R)                                                                 salida del tren
 λ_R(t)·f ─────► [1] Boletería (s=2) ──┐                                         (tiempo total =
 λ_R(t)·(1−f−g) ─ tarjeta EFE ─────────┼─► [2] Torniquetes R (s=10) ─► [3] Andén R ─► salida − llegada)
 λ_R(t)·g ─────── tarjeta bancaria ────┘                                 (puertas abiertas solo
                                                                          en la ventana de cada tren)
NOS (clase N)
 λ_N(t) ─────────────────────────────────► [4] Torniquetes N (s=6) ──► [5] Andén N ─► salida
                                                                         (abre 2 min, cada 6 min)
```

| Nodo | Qué es | s | Servicio | Origen |
|---|---|---|---|---|
| 1 | Boletería Rancagua (recarga con persona) | 2 (base), 4 (mejora) | Triangular(0,5; 1; 4) min, media 1,83 min | [O] |
| 2 | Torniquetes Rancagua | 10 | Tarjeta EFE: Triangular(1; 2; 5) s · bancaria: Triangular(2; 3; 7) s | [O] s, [S] tiempos |
| 3 | Andén Rancagua → subir al tren | puertas del tren, **solo durante su ventana** | Uniforme(1,2; 2,4) s por pasajero y puerta | [S] |
| 4 | Torniquetes Nos | 6 | Triangular(1; 2; 5) s (bip! / pase escolar) | [S] |
| 5 | Andén Nos → subir al tren | puertas del tren, 2 min antes de cada salida | Uniforme(1,2; 2,4) s | [P] frecuencia, [O] 2 min |

**Clases de pasajero en CIW:** 0 = Rancagua que recarga · 1 = Rancagua con tarjeta EFE cargada · 2 = Rancagua con
tarjeta bancaria · 3 = Nos. La clase define por dónde entra y el tiempo de validación en el nodo 2.

**Requisitos del enunciado que cumple:**
- **≥ 2 colas en serie:** boletería → torniquetes → andén (3 en serie para la clase 0); torniquetes → andén en las demás.
- **≥ 1 cola con s ≥ 3:** torniquetes Rancagua (s = 10) y Nos (s = 6); andenes con varias puertas; boletería con s = 4 en la mejora.
- **No resoluble con fórmulas del ramo:** llegadas no homogéneas en el tiempo; servicios no exponenciales; cuatro
  clases con ruteo distinto; servidores (puertas) que existen solo en ventanas **aleatorias e irregulares** que
  dependen del itinerario; el tiempo de interés (hasta la salida del tren) no es el tiempo en la red. Ninguna
  fórmula M/M/s ni M/G/s cubre esto. Las fórmulas solo se usan para validar casos simplificados (sección 5.4).

---

## 4. Parámetros y cuentas

### 4.1 Ventana de simulación

- Reloj en minutos con t = 0 a las **17:00**. Calentamiento 17:00–17:30 (t = 0–30): se descarta.
- Llegadas desde t = 0 hasta t = 210 (20:30). Después, tasa 0.
- Se simula hasta t = 240 (21:00) para que salga el tren de las 20:35 y todos los pasajeros medidos terminen.
- Métricas sobre los pasajeros que **llegan entre 17:30 y 20:30**. 30 réplicas, IC 95 %.

### 4.2 Demanda: cuenta explícita de λ

**Rancagua** (todo [C] desde [P] + [S]):

| Paso | Valor | Origen |
|---|---|---|
| Pasajeros por día hábil (ambos sentidos) | 30.000 | [P] récord 30.670; se redondea a la baja (un récord no es un día típico) |
| Hacia el sur (mitad) | 15.000 | [S] viajes de ida y vuelta |
| Que suben en Alameda | 75 % → 11.250 | [S] Alameda es el origen principal; el resto sube en estaciones intermedias |
| En la punta 17:30–20:30 | 40 % → **N_R = 4.500 pax** | [S] el regreso de quienes viajan por trabajo o estudio se concentra en la tarde |
| λ_R promedio | 4.500 / 180 = **25 pax/min** | [C] |

**Nos** ([C] desde [P] + [S]):

| Paso | Valor | Origen |
|---|---|---|
| EFE Central, 1er sem. 2025 | 14,47 M | [P] |
| Días hábiles equivalentes del semestre | 125 hábiles + 56 de fin de semana × 0,5 = 153 | [S] fin de semana a mitad de demanda |
| EFE Central por día hábil | 14,47 M / 153 ≈ 94.600 | [C] |
| Menos Rancagua (30.000) y otros servicios (~2.000) | ≈ 62.600 pax/día en Nos | [C] / [S] |
| Hacia el sur | 31.300 | [S] |
| Que suben en Alameda | 60 % → 18.800 | [S] Nos tiene más estaciones intermedias con combinación a Metro |
| En la punta 17:30–20:30 | 35 % → **N_N ≈ 6.600 pax** | [S] |
| λ_N promedio | ≈ 36,5 pax/min | [C] |

### 4.3 Perfil por bloques de 30 min (`PoissonIntervals`)

Pesos relativos [S] (peak 18:30–19:30, que coincide con lo observado): 17:00 0,7 · 17:30 0,9 · 18:00 1,1 ·
18:30 1,4 · 19:00 1,4 · 19:30 1,0 · 20:00 0,7. λ del bloque = N × peso / Σpesos(17:30–20:30 = 6,5) / 30.

| Bloque | 17:00* | 17:30 | 18:00 | 18:30 | 19:00 | 19:30 | 20:00 |
|---|---|---|---|---|---|---|---|
| λ_R (pax/min) | 16,2 | 20,8 | 25,4 | **32,3** | **32,3** | 23,1 | 16,2 |
| λ_N (pax/min) | 23,6 | 30,3 | 37,1 | **47,2** | **47,2** | 33,7 | 23,6 |

\* calentamiento.

En CIW: `ciw.dists.PoissonIntervals(rates=[...], endpoints=[30, 60, …, 210], max_sample_date=210)`, una por
clase, con la tasa de la clase = λ del servicio × su fracción (f, g, 1−f−g). Verificar la firma exacta en CIW 3.2.7
al implementar.

### 4.4 Chequeo de capacidad por tren [C]

Pasajeros que llegan entre la salida anterior y la propia (λ_R por bloque):

| Salida | 17:30 | 18:00 | 18:20 | 18:30 | 18:45 | 19:00 | **19:40** | 20:15 | 20:35 |
|---|---|---|---|---|---|---|---|---|---|
| Pax | 404 | 623 | 508 | 254 | 485 | 485 | **≈ 1.200** | 704 | 242 |

- Todos caben en una unidad de 717, **salvo el de 19:40**: junta 40 min de peak y necesita **doble unidad (1.434)**.
  Supuesto base: los trenes de punta salen en doble composición → **confirmar por observación** [O].
- Con demanda ×1,2 el de 19:40 llega a ≈ 1.440 > 1.434: **se pasa de capacidad** aun en doble. Este es el
  argumento operativo para la salida de 19:20 (con ella: 19:20 ≈ 646 y 19:40 ≈ 554).
- Nos: 47,2 pax/min × 6 min ≈ **283 pax por tren** < 512. Sin problema de capacidad en el caso base.
- En la simulación se cuenta, por réplica, cuántos suben a cada tren y cuántos superan la capacidad
  (indicador de hacinamiento). CIW no limita la capacidad de un servidor programado: el chequeo es ex post.

### 4.5 Boletería y calibración de la fracción *f*

- s = 2 [O]. Servicio Triangular(0,5; 1; 4) min [O]: media 1,83 min, CV² = 0,18 → capacidad 2 / 1,83 = **1,09 pax/min**.
- Meta [O]: **Lq promedio entre 5 y 20 personas en la hora peak (18:30–19:30)**.
- Estimación inicial con M/G/2 estacionario (Lq ≈ Lq(M/M/2) · (1 + CV²)/2, con Lq(M/M/2) = 2ρ³/(1−ρ²)):

| ρ | 0,90 | 0,93 | 0,95 | 0,97 |
|---|---|---|---|---|
| Lq aprox. | 4,5 | 7,0 | 10,4 | 18,2 |
| f = ρ · 1,09 / 32,3 | 3,0 % | 3,1 % | 3,2 % | 3,3 % |

- **Valor inicial f ≈ 3 %**. En la simulación se barre f entre 2 % y 5 % (paso 0,25 %) y se elige el valor cuyo Lq
  promedio de la hora peak quede **cerca del centro del rango observado (~10)**. La aproximación es solo un punto de
  partida: el peak dura 1 h y la fila no llega a régimen estacionario.
- **Justificación de ~3 %** (≈ 135 recargas en 3 h de 4.500 pasajeros): la mayoría viaja todos los días y recarga
  por semana o por mes, no en cada viaje; quienes pagan con tarjeta bancaria (desde may-2026) no pasan por la
  boletería. Con 2 boleteros, ~135 recargas usan ~69 % de su tiempo en promedio y ~90 % en el peak, lo que
  explica una fila que crece y se vacía, como se observa.
- Limitación declarada: en la realidad la fila crece antes de cada salida (la gente llega pensando en su tren).
  Las llegadas Poisson no reproducen esa sincronía; se calibra al **promedio** observado.
- Fracción con tarjeta bancaria en el caso base: **g = 10 %** [S] (medio de pago nuevo; observar).

### 4.6 Torniquetes

| | Rancagua | Nos |
|---|---|---|
| s | 10 [O] | 6 [S] (sin cifra pública; contar en terreno; sensibilizar 4–8) |
| Validación | Triangular(1; 2; 5) s, media 2,7 s · bancaria Triangular(2; 3; 7) s, media 4 s | Triangular(1; 2; 5) s |
| Capacidad | ≈ 225 pax/min | ≈ 135 pax/min |
| ρ en el peak | ≈ 0,14 | ≈ 0,35 |

Con llegadas continuas los torniquetes no son el cuello de botella; las pruebas de carga buscan su límite.
**Dato por confirmar [O]:** ¿se puede esperar en el andén de Rancagua con las puertas cerradas o el acceso se
abre recién cuando el tren está listo? Si es lo segundo, la llegada a los torniquetes viene en ráfagas y la cola
de torniquetes crece mucho; el modelo se ajustaría (torniquetes también programados).

### 4.7 Trenes a Rancagua: itinerario y ventana de puertas

Salidas desde Alameda en la ventana [A]: **17:05** y **17:30** (tarifa baja $2.920); **18:00, 18:20, 18:30, 18:45,
19:00, 19:40, 20:15, 20:35** (tarifa alta $3.300). Intervalos de 10 a 40 min; el más largo, 19:00–19:40, cae en el peak.

- Solo 5 trenes llegan desde Rancagua en el rango (18:00, 19:15, 19:30, 20:05, 20:50) [A] → varios salen de cocheras;
  la hora de apertura **no se puede deducir del itinerario**.
- Ventana por tren k [O]: D_k ~ Triangular(2; 15; 25) min, independiente por tren y por réplica.
- Apertura: `abre_k = max(salida_k − D_k, salida_{k−1})`. La ventana de un tren no empieza antes de que salga el
  anterior, así que nunca hay dos trenes abiertos a la vez y quien sube siempre lo hace en el próximo en salir (la
  regla “sube al que sale primero” queda garantizada por construcción).
- `ciw.Schedule(numbers_of_servers=[0, P, 0, P, …, 0], shift_end_dates=[abre_1, salida_1, abre_2, …, T_fin])`
  **generado en cada réplica**, con el último turno cerrado hasta más allá de t = 240 para que **no se repita de
  forma cíclica**. Si `abre_k = salida_{k−1}`, se fusionan los turnos (las fechas deben ser crecientes).
- P = puertas del tren: 12 [S] (por confirmar [O]). Si una puerta queda sin servidor con alguien subiendo, ese
  pasajero termina de subir (sin interrupción).
- **Tiempo total del pasajero** = `salida_k − llegada`, donde k es el tren cuya ventana contiene su hora de
  embarque. Se calcula en el posproceso a partir de los registros de CIW y del itinerario de la réplica.

### 4.8 Tren Nos

- Salidas cada 6 min en punta [P]; puertas abiertas 2 min antes de salir [O]. Itinerario regular, sin aleatoriedad.
- Mismo generador de `ciw.Schedule` (ventanas de 2 min, sin ciclo). Puertas: 12 [S].
- Tiempo total = salida del tren − llegada, igual que en Rancagua.

---

## 5. Implementación en CIW (no escrita todavía)

### 5.1 Archivos en `src/`

| Archivo | Contenido |
|---|---|
| `parametros.py` | Todos los parámetros con su etiqueta de origen [P]/[A]/[O]/[S]/[C] en un comentario |
| `itinerario.py` | Salidas Rancagua y Nos; genera las ventanas y el `ciw.Schedule` de cada réplica |
| `modelo.py` | Construye la red (5 nodos, 4 clases, `PoissonIntervals`, servicio por clase) |
| `metricas.py` | Por nodo y por clase: λ efectiva, ρ, L, Lq, W, Wq; tiempo total hasta la salida; Lq en la hora peak; pax por tren y sobre capacidad; percentil 90 |
| `simular.py` | 30 réplicas del caso base, IC 95 % → `resultados/base.csv` |
| `calibrar.py` | Barrido de f para la meta de Lq de boletería |
| `pruebas_carga.py` | Barrido de demanda y de f; límites de saturación |
| `escenarios.py` | Base y mejoras, ×1,0 y ×1,2 |
| `economia.py` | Tarifa efectiva, ingresos, costos, margen y costo total por escenario |
| `graficos.py` | Figuras para la presentación → `resultados/` |
| `validacion.py` | Casos simplificados contra fórmulas (5.4) |

### 5.2 Métricas

- Por nodo: λ efectiva, **ρ** (tiempo ocupado / tiempo-servidor disponible; en andenes, solo el tiempo con puertas
  abiertas), **L, Lq** (promedio en el tiempo, integrando la cantidad en el sistema), **W, Wq**.
- Por clase: tiempo en la red y **tiempo total hasta la salida del tren** (media, p90).
- Boletería: **Lq de la hora peak** (calibración) y máximo de fila.
- Por tren: pasajeros que suben y exceso sobre la capacidad.

### 5.3 Réplicas y semillas

30 réplicas por configuración, semilla = número de réplica (mismas semillas en todos los escenarios: números
aleatorios comunes, para que las diferencias entre escenarios no sean ruido). IC 95 % con t de Student.

### 5.4 Validación del modelo

- Boletería sola con llegadas Poisson constantes y servicio exponencial (M/M/2) vs fórmula analítica.
- Torniquetes con s = 10 (M/M/10) vs fórmula.
- Andén con tren regular y llegadas constantes: espera media ≈ (headway − ventana)/2 vs simulación.

### 5.5 Trampas conocidas de CIW 3.2.7

`Schedule(numbers_of_servers, shift_end_dates)` (no `shifting_times`) · `Triangular(lower, mode, upper)` ·
matriz de ruteo en `float` · proteger promedios de nodos sin clientes · el `Schedule` se repite cíclicamente si
el último turno termina antes del fin de la simulación.

---

## 6. Pruebas de carga (límites máximos)

1. **Multiplicador de demanda** m = 1,0 a 3,0 (paso 0,1) sobre λ_R y λ_N. Para cada nodo, el m en que:
   boletería: Lq del peak > 20 o Wq > 10 min · torniquetes: ρ > 0,85 o Wq > 1 min · tren: algún tren supera su capacidad.
2. **Fracción f** de 1 % a 8 %: f máxima que soportan 2 y 4 boleterías.
3. **Ventana de puertas** más corta (Triangular(1; 5; 10)): efecto de los atrasos en la espera y la congestión al subir.
4. **Torniquetes Nos** 4–8 (sensibilidad del supuesto).

Resultado esperado (a confirmar): primero se satura la **boletería** (con m ≈ 1,05–1,1 ya supera la fila observada),
después la **capacidad del tren de 19:40** (m ≈ 1,2) y muy lejos los torniquetes (m > 5).

---

## 7. Mejoras y re-simulación

| Escenario | Cambio | Qué ataca | Costo de operación extra |
|---|---|---|---|
| B | Caso base | — | — |
| M1 | **4 boleterías** en punta (s = 4) | Fila de boletería | 2 boleteros media jornada |
| M2 | **Tarjeta bancaria** en el torniquete: g 10 % → 30 %; la mitad de quienes recargaban deja de hacerlo (f → f/2) | Fila de boletería, sin personal extra | Comisión bancaria (~1,5 % de la tarifa de quienes migran) + campaña |
| M3 | **Salida a las 19:20** (unidad simple) | Hueco de 40 min en el peak y capacidad del 19:40 | 2 viajes × 82 km × costo por tren-km |
| M4 | M1 + M2 | Boletería | Suma |
| M5 | M2 + M3 | Boletería + itinerario, sin personal extra | Suma |
| M6 | M1 + M2 + M3 | Todo | Suma |

Cada escenario se corre con demanda **×1,0 y ×1,2**. Justificación del ×1,2: 29.070 (jul-2025) → 30.670
(abr-2026) = +5,5 % en 9 meses ≈ **+7,4 % anual**; a ese ritmo la demanda sube 20 % en ~2,5 años.

Para cada escenario: tabla antes/después (Wq boletería, Lq peak, tiempo total medio y p90, pax del 19:40, ρ),
nuevo límite de demanda m y costo total (sección 8.5). La conclusión es el escenario recomendado con números.

---

## 8. Dimensión económica (día hábil completo, servicio Rancagua)

### 8.1 Tarifa efectiva

**Tarifas Rancagua [A]:** Alameda–Rancagua general $3.300 (alta) / $2.920 (baja); estudiante $1.750 fijo; adulto mayor
$1.590; discapacidad paga general. Estudiante por tramo: San Bernardo $710; Buin, Paine y Hospital $1.060; Mostazal $1.750.

**Tarifa general de tramos intermedios: falta** → la consulta el integrante en la app [A]. Provisional [C]:
estudiante del tramo × (general / estudiante de Rancagua), con tope en la tarifa a Rancagua; adulto mayor proporcional.

| Destino (desde Alameda) | Peso [S] | General alta / baja | Estudiante | Adulto mayor |
|---|---|---|---|---|
| San Bernardo | 15 % | 1.339 / 1.185 (prov.) | 710 [A] | 645 (prov.) |
| Buin–Paine–Hospital | 30 % | 1.999 / 1.769 (prov.) | 1.060 [A] | 963 (prov.) |
| Mostazal–Graneros | 15 % | 3.300 / 2.920 (prov.) | 1.750 [A] | 1.590 (prov.) |
| Rancagua | 40 % | 3.300 / 2.920 [A] | 1.750 [A] | 1.590 [A] |

Mezcla por tipo [S]: general 67 %, estudiante 20 %, adulto mayor 8 %, discapacidad 5 % (paga general). Justificación:
la mayoría viaja por trabajo; los estudiantes son un grupo grande de los que van a universidades de Santiago; el
adulto mayor viaja menos en punta. Pasajeros en horario alto: **65 %** [S] (los viajes por trabajo se concentran en
las salidas de horario alto: 14 de las 28 salidas al sur).

**Resultado provisional [C]:** tarifa media en horario alto ≈ $2.261, en bajo ≈ $2.045 → **tarifa efectiva ≈ $2.185**.
Se recalcula cuando estén las tarifas generales de tramos. Sensibilidad: ±10 % en la mezcla.

**Nos [A]+[S]:** punta bip! $895, estudiante $260; mezcla 80 % general / 20 % estudiante → **≈ $768** por viaje en
punta (sin tarifa de adulto mayor en la fuente: se asume que paga general). El Nos no se evalúa económicamente
completo (las mejoras no lo tocan); entra en el costo de espera.

### 8.2 Ingresos diarios

30.000 pax/día × $2.185 ≈ **$65,6 M/día** (provisional). Con ×1,2: ≈ $78,7 M/día.

### 8.3 Costos diarios [S] (todos sensibilizados)

| Ítem | Cuenta | $/día |
|---|---|---|
| Trenes | 56 viajes × 82 km = 4.592 tren-km × $9.000/tren-km (energía, conductor, mantención; sin infraestructura) | ≈ 41,3 M |
| Personal | ~24 boleteros (2 en Alameda + 1 por estación, 2 turnos) y ~60 de estación, guardias y supervisión; costo empresa $1,1–1,2 M/mes / 30 | ≈ 3,3 M |
| Equipos | ~50 torniquetes y ~30 puestos de boletería: amortización a 10 años + mantención 10 %/año | ≈ 0,4 M |
| **Total** | | **≈ 45,0 M** |

**Margen diario provisional ≈ $20,5 M (~31 %).** Punto de equilibrio: el margen se anula con ~$13.500/tren-km;
se muestra en la presentación para defender el supuesto de $9.000. Nota de defensa: EFE como empresa recibe
transferencias del Estado; aquí se evalúa el **margen operativo del servicio**, no la empresa completa.

### 8.4 Costo extra de cada mejora

- M1: 2 boleteros media jornada ≈ $1,2 M/mes → ≈ $40.000/día.
- M2: comisión bancaria ~1,5 % sobre la tarifa de quienes migran + campaña (costo único, prorrateado a un año).
- M3: 2 × 82 km × $9.000 ≈ $1,48 M/día. Sin demanda nueva (supuesto conservador).

### 8.5 Costo total por escenario

**Costo total = costo de operación diario + costo de la espera**, con costo de espera = Σ pasajeros de la punta ×
tiempo total medio (simulado) × valor del tiempo ($/h, MDSF por verificar). La espera de la mañana se toma como
despreciable (observado). Se muestran el margen diario y cuánto cambia con cada mejora, y el costo total para
elegir. Si M3 no se paga con la espera ahorrada, se defiende por capacidad (sección 4.4).

---

## 9. Datos que debe confirmar el integrante que viaja a diario

1. Si los trenes de punta salen en **doble unidad** (sobre todo el de 19:40) y qué tipo de tren es.
2. Cantidad de **torniquetes del Tren Nos** y si son ~10 los de Rancagua.
3. Si se puede **esperar en el andén** de Rancagua antes de que abran las puertas (sección 4.6).
4. **Puertas** por tren (Rancagua y Nos).
5. Cronometrar ~20 recargas en boletería y ~20 validaciones en torniquete (efectivo, tarjeta, bancaria).
6. Anotar el largo de la fila de boletería y la hora de apertura de puertas en varios días (valida la calibración y D_k).
7. Tarifas **generales** de tramos intermedios en la app (San Bernardo, Buin, Paine, Hospital, Mostazal, Graneros).
8. Proporción aproximada de gente pagando con tarjeta bancaria.

---

## 10. Entregables (rúbrica 4)

```
trabajo-2-efe/
├── README.md                     instalar y correr (pip install -r requirements.txt; python src/simular.py)
├── requirements.txt              ciw==3.2.7
├── src/                          código (sección 5.1)
├── resultados/                   CSV y gráficos generados
├── prompts/registro-prompts.md   cada prompt con fecha, etapa, qué hizo el agente y decisiones
└── presentacion/                 diapositivas (PDF)
```

El repositorio de entrega debe ser accesible para el profesor.

## 11. Presentación (rúbrica 5, 30 pts)

Identidad visual UTEM. ~14–16 láminas, repartidas entre todos:

1. Portada · 2. **Problema**: Alameda en la tarde, dos servicios, fila de boletería · 3. Diagrama de la red ·
4. **Decisiones de diseño** y por qué no es M/M/s · 5. **Origen de los datos** ([P]/[A]/[O]/[S]/[C]) ·
6. Cuenta de λ y perfil por bloques · 7. Itinerario irregular y ventana de puertas · 8. Calibración de la boletería ·
9. Implementación CIW (fragmento del `Schedule` por réplica) · 10. Resultados base: W, L, Wq, Lq, ρ por nodo y
tiempo total · 11. Pruebas de carga y límites · 12. Mejoras: antes/después (×1,0 y ×1,2) · 13. Economía: tarifa
efectiva, margen, costo total · 14. **Evidencia de cumplimiento** (requisito ↔ lámina) · 15. Conclusiones y recomendación.

Preguntas que hay que poder responder: ¿de dónde sale λ?, ¿por qué 3 % en boletería?, ¿por qué triangular?, ¿por
qué la ventana es aleatoria?, ¿por qué no M/M/s?, ¿cuántas réplicas y por qué?, ¿la salida de 19:20 se paga?,
¿qué pasa si el costo por tren-km es mayor?

## 12. Próximos pasos

| Paso | Tarea |
|---|---|
| 1 | Confirmar con el profesor la fecha de entrega y presentación |
| 2 | Integrante: datos de la sección 9 |
| 3 | Código: parámetros, itinerario, modelo, métricas, validación |
| 4 | Calibración de f, caso base con 30 réplicas |
| 5 | Pruebas de carga, escenarios ×1,0 y ×1,2, economía |
| 6 | Gráficos, README, presentación UTEM, ensayo |
