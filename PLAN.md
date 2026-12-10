# Plan — Trabajo 2 INFB8091: simulación de colas en Estación Alameda (EFE Central)

Servicios: **Tren Nos** y **tren Alameda–Rancagua**, ambos con salida desde Estación Alameda.
Fechas: el enunciado fijaba entrega el jue 3-dic-2026; hoy es 8-dic → **confirmar fecha vigente con el profesor**.

> Versión 2 del plan (prompt #2, 8-dic-2026). Reemplaza el diseño de la versión 1 (tótems → torniquetes → andén,
> solo Tren Nos, λ = 45 pax/min). En la sección 0 está qué cambió y por qué.
>
> **v2.1 (prompt #3):** el integrante respondió la sección 9 (tren a Rancagua simple de 717; Nos doble; 2 vías con
> ventanas que se pueden traslapar; descenso y ventilación antes de subir; se espera dentro del andén; tarifas generales
> por tramo). Se programó la simulación, se calibró la boletería (f = 4,0 %) y se corrió el caso base (sección 5.6).
>
> **v2.2 (prompt #4):** pruebas de carga ×0,8–×2,0 con criterio de saturación (sección 6), comparación con M/M/2,
> escenarios E1–E5 a ×1,0 y ×1,2 (sección 7), economía con sensibilidad (sección 8), gráficos UTEM, comando único
> `python src/ejecutar_todo.py` y README completo. **Recomendación: E4** (4 boleterías + salida 19:20).
>
> **v2.3 (prompt #5):** prueba de carga extendida a ×0,5 (límite del itinerario actual: 62 % de la demanda,
> 15,5 pax/min), escenario **E6** (E4 + capacidad en el peak, variantes E6a unidad doble y E6b salidas extra) y
> revisión de idioma (CSV con sí/no e «infinito», columnas `porc_` en vez de `pct_`).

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
| Capacidad tren Nos (X'Trapolis Modular, 2 coches) | 512 pax por unidad → **1.024** (doble) | [P] + [O] | [Alstom, jul-2025](https://www.alstom.com/es/press-releases-news/2025/7/alstom-y-efe-firman-contrato-para-mantener-la-alta-confiabilidad-del-servicio-santiago-nos); el Nos corre con dos unidades acopladas [O] |
| Capacidad tren Rancagua | **717** pax, tren simple de 3 coches | [P] + [O] | [Radio Agricultura](https://www.radioagricultura.cl/noticias/nacional/ministerio-de-transportes-y-efe-presentaron-los-nuevos-trenes-del-servicio-rancagua_20211215/); corre como una sola unidad [O] |
| Vías del servicio Rancagua en Alameda | 2 (a veces 3) | [O] | Puede haber dos trenes abiertos a la vez |
| Descenso y ventilación antes de subir | 2–4 min | [O] | Se resta de la ventana de puertas |
| Se espera dentro del andén; llegadas a torniquetes sin ráfagas | — | [O] | Valida el diseño torniquetes → andén |
| Distancia Alameda–Rancagua | ~82 km | [P] | |
| Salidas a Rancagua y tramo horario | 17:05 … 20:35 (sección 4.7) | [A] | |
| Llegadas desde Rancagua 18:00–20:50 | 5 trenes | [A] | |
| Itinerario del día completo | 28 salidas por sentido | [A] | |
| Tarifas Rancagua (general por tramo alta/baja, estudiante, adulto mayor) | sección 8.1 | [A] | Generales desde Estación Central, consultadas por el integrante |
| Tarifa Nos punta bip! / estudiante | $895 / $260 | [A] | efe.cl / app |
| Accesos, torniquetes y tarjetas separados Nos / Rancagua | — | [O] | |
| Medios de pago Rancagua (tarjeta propia, especiales, bancaria desde may-2026) | — | [O] | |
| Boleterías con persona: 4 instaladas, 2 atendiendo | s = 2 | [O] | |
| Fila de boletería en la tarde | 5–20 personas; mañana casi nada | [O] | Se usa como meta de calibración |
| Tiempo de recarga | < 5 min; efectivo más rápido que tarjeta | [O] | → Triangular(0,5; 1; 4) min |
| Torniquetes Rancagua | ~10 | [O] | aproximado |
| Ventana de puertas abiertas Rancagua | 15–20 min normal; a veces casi a la hora | [O] | → tren en el andén Triangular(2; 15; 25) min antes de salir, menos 2–4 min de descenso y ventilación |
| Puertas Nos abiertas antes de salir | ~2 min | [O]/[S] | |
| Torniquetes Nos | 6 | [S] | No se encontró cifra pública; **contar en terreno** |
| Tiempo de validación | Triangular de 1–7 s | [S] | Idealmente cronometrar 20–30 pasadas [O] |
| Perfil de demanda por bloque de 30 min | sección 4.3 | [S] | Peak 18:30–19:30 coincide con lo observado |
| Reparto de demanda (sentido, estación, horario) | sección 4.2 | [S] | Se sensibiliza |
| Mezcla por tipo de pasajero y destino | sección 8.1 | [S] | Se sensibiliza |
| Costo por tren-km, sueldos, equipos | sección 8.3 | [S] | Se muestra el punto de equilibrio |
| Valor del tiempo | ~$3.000/h | [S] | Supuesto del grupo; fuente a citar: MDSF, *Precios Sociales 2025*, Tabla 2.1 |
| Puertas por tren | Rancagua 6 · Nos 8 | [S] | 2 puertas por lado y coche |
| λ por bloque y por servicio | sección 4.2–4.3 | [C] | |
| Fracción que pasa por boletería *f* | **4,0 %** | [C] | Calibrada en la simulación (sección 4.5) |
| Tarifa efectiva promedio | Rancagua ≈ **$2.205**; Nos ≈ $768 | [C] | Sección 8.1 |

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
| 3 | Andén Rancagua → subir al tren | 6 puertas del **próximo tren**, solo durante su ventana | Uniforme(1,2; 2,4) s por pasajero y puerta | [S] |
| 4 | Torniquetes Nos | 6 | Triangular(1; 2; 5) s (bip! / pase escolar) | [S] |
| 5 | Andén Nos → subir al tren | 8 puertas, 2 min antes de cada salida | Uniforme(1,2; 2,4) s | [P] frecuencia, [O] 2 min |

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
- Se simula hasta t = 300 (22:00) e incluye la salida de 21:20 [A], para que los que no caben en el de 20:35
  (o llegan tarde a la boletería) tengan tren y todos los pasajeros medidos terminen.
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
clase, con la tasa de la clase = λ del servicio × su fracción (f, g, 1−f−g). Se usa una subclase
(`PoissonIntervalsCopiable`) que muestrea igual pero se puede copiar en Python ≥ 3.14 (ver 5.5).

### 4.4 Chequeo de capacidad por tren [C]

Pasajeros que llegan entre la salida anterior y la propia (λ_R por bloque):

| Salida | 17:30 | 18:00 | 18:20 | 18:30 | 18:45 | 19:00 | **19:40** | 20:15 | 20:35 |
|---|---|---|---|---|---|---|---|---|---|
| Pax | 404 | 623 | 508 | 254 | 485 | 485 | **≈ 1.200** | 704 | 242 |

- El integrante confirmó que el tren a Rancagua corre **simple (717)** [O]. Todos caben, **salvo el de 19:40**:
  junta 40 min de peak (≈ 1.200 pax) y **deja abajo a unos 480 pasajeros**, que toman el de 20:15, que a su
  vez se llena. La simulación lo confirma (sección 5.6). Es el argumento operativo para la salida de 19:20
  (con ella: 19:20 ≈ 646 y 19:40 ≈ 554).
- Nos: 47,2 pax/min × 6 min ≈ **283 pax por tren** < 1.024 (doble unidad [O]). Sin problema de capacidad.
- CIW no limita la capacidad de un servidor programado. La capacidad se aplica al asignar pasajeros a trenes
  (`simulacion.asignar_trenes`): el que no cabe se queda en el andén y sube al siguiente tren con espacio, y su
  tiempo total se cuenta hasta la salida de ese tren.

### 4.5 Boletería y calibración de la fracción *f*

- s = 2 [O]. Servicio Triangular(0,5; 1; 4) min [O]: media 1,83 min, CV² = 0,18 → capacidad 2 / 1,83 = **1,09 pax/min**.
- Meta [O]: **Lq promedio entre 5 y 20 personas en la hora peak (18:30–19:30)**.
- Estimación inicial con M/G/2 estacionario (Lq ≈ Lq(M/M/2) · (1 + CV²)/2, con Lq(M/M/2) = 2ρ³/(1−ρ²)):

| ρ | 0,90 | 0,93 | 0,95 | 0,97 |
|---|---|---|---|---|
| Lq aprox. | 4,5 | 7,0 | 10,4 | 18,2 |
| f = ρ · 1,09 / 32,3 | 3,0 % | 3,1 % | 3,2 % | 3,3 % |

- Valor inicial con la fórmula: f ≈ 3 %. **Calibración en la simulación** (`src/calibrar.py`, 30 réplicas por
  punto, mismas semillas):

| f | 3,0 % | 3,25 % | 3,5 % | 3,75 % | **4,0 %** | 4,25 % | 4,5 % |
|---|---|---|---|---|---|---|---|
| Lq boletería, hora peak | 2,4 | 3,6 | 4,8 | 7,6 | **9,6** | 13,3 | 16,1 |
| Réplicas con Lq entre 5 y 20 | 10 % | 23 % | 40 % | 77 % | **87 %** | 83 % | 77 % |

- Interpolando Lq = 10 entre 4,0 % y 4,25 % da 4,03 % → **f = 4,0 %** (en `parametros.py`). La fórmula estacionaria
  subestimaba porque el peak dura 1 h y la fila no alcanza a llegar a régimen: hace falta más carga para ver la
  fila observada.
- **Justificación de 4 %** (≈ 180 recargas en 3 h de 4.500 pasajeros, 1 de cada 25): la mayoría viaja todos los
  días y recarga por semana o por mes, no en cada viaje; quienes pagan con tarjeta bancaria (desde may-2026) no
  pasan por la boletería. Con 2 boleteros, la boletería trabaja al 89 % en promedio y al 98 % en el peak: la fila
  crece y se vacía, como se observa.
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
**Confirmado [O]:** el pasajero valida al entrar (el cobro por distancia se cierra al validar en destino) y espera
dentro del andén; las llegadas a los torniquetes no vienen en ráfagas. El diseño torniquetes → andén se mantiene.

### 4.7 Trenes a Rancagua: itinerario y ventana de puertas

Salidas desde Alameda en la ventana [A]: **17:05** y **17:30** (tarifa baja $2.920); **18:00, 18:20, 18:30, 18:45,
19:00, 19:40, 20:15, 20:35** (tarifa alta $3.300). Intervalos de 10 a 40 min; el más largo, 19:00–19:40, cae en el peak.

- Solo 5 trenes llegan desde Rancagua en el rango (18:00, 19:15, 19:30, 20:05, 20:50) [A] → varios salen de cocheras;
  la hora de apertura **no se puede deducir del itinerario**.
- Por tren k y réplica [O]: el tren queda en el andén D_k ~ Triangular(2; 15; 25) min antes de salir; primero baja
  la gente y se ventila, Uniforme(2; 4) min; recién ahí abren las puertas para subir. Si llegó tan atrasado que
  la ventana quedaría vacía, abre igual 1 min antes de salir [S].
- **2 vías [O]:** `en_andén_k = max(salida_k − D_k, salida_{k−2})` (el tren k ocupa la vía que deja el k−2) y
  `abre_k = min(en_andén_k + ventilación_k, salida_k − 1)`. Puede haber **dos trenes abiertos a la vez**.
- **Regla de subida [O] + [S]:** si hay dos abiertos, el pasajero sube al que sale primero [O]. Si solo está
  abierto el que sale después, espera al que sale antes [S] (es el que lo deja antes en destino). En CIW esto se
  implementa así: el `Schedule` del andén tiene P puertas solo cuando el **próximo tren en salir** está abierto.
- `ciw.Schedule(numbers_of_servers, shift_end_dates)` **generado en cada réplica**, con el último turno (0 puertas)
  cerrado en t = 10⁶ para que **no se repita de forma cíclica**; los tramos iguales consecutivos se fusionan. Cada
  tren sortea D_k y la ventilación con un generador propio (semilla de la réplica + hora de salida): si un
  escenario agrega la salida de 19:20, los demás trenes conservan sus sorteos (números aleatorios comunes).
- P = 6 puertas [S]. Si las puertas se cierran con alguien subiendo, ese pasajero termina de subir.
- **Asignación a trenes y tiempo total:** cada pasajero toma el primer tren que sale después de su **entrada al
  andén** y que tiene espacio (717). Se asigna por la entrada al andén y no por la hora de subida que registra
  CIW porque, si un tren llega muy atrasado, su ventana dura 1–3 min y las 6 puertas no alcanzan a subir a todos:
  en la realidad el tren espera a que suba la gente del andén. **Tiempo total** = `salida del tren asignado −
  entrada a la estación`.

### 4.8 Tren Nos

- Salidas cada 6 min en punta [P]; puertas abiertas 2 min antes de salir [O]. Itinerario regular, sin aleatoriedad.
- Mismo generador de `ciw.Schedule` (ventanas de 2 min, sin ciclo). Primera salida 17:03 [S] (la fase no cambia
  los promedios). Doble unidad: capacidad 1.024 [P]+[O], 8 puertas [S].
- Tiempo total = salida del tren − llegada, igual que en Rancagua.

---

## 5. Implementación en CIW

### 5.1 Archivos en `src/`

| Archivo | Estado | Contenido |
|---|---|---|
| `parametros.py` | ✅ | Todos los parámetros con su etiqueta [P]/[A]/[O]/[S]/[C] y su justificación; `config_base()` para los escenarios |
| `modelo.py` | ✅ | Itinerarios y ventanas por réplica, `ciw.Schedule` de andenes, red de 5 nodos y 4 clases con `PoissonIntervals` |
| `simulacion.py` | ✅ | Réplicas, métricas por estación y clase, asignación a trenes con capacidad, IC 95 %, CSV |
| `calibrar.py` | ✅ | Barrido de f para la meta de Lq de boletería → `resultados/calibracion_fraccion_boleteria.csv` |
| `validacion_mm3.py` | ✅ | M/M/3 en CIW vs Erlang C → `resultados/validacion_mm3.csv` |
| `caso_base.py` | ✅ | 30 réplicas del caso base → `resultados/base_*.csv` |
| `comparacion_formulas.py` | ✅ | Boletería: M/M/2 y M/G/2 (λ promedio, λ peak, por bloque) vs simulación |
| `escenarios.py` | ✅ | Base y E1–E6b, ×1,0 y ×1,2, 30 réplicas → `escenarios_*.csv` |
| `pruebas_carga.py` | ✅ | Demanda ×0,5–×2,0, 10 réplicas por punto; límites por componente y escenario y límite interpolado del tren en pax/min → `carga_*.csv` |
| `economia.py` | ✅ | Ingresos, costos, margen, costo de espera, costo total y sensibilidad al tren-km → `economia_*.csv` |
| `sensibilidad.py` | ✅ | Un supuesto [S] a la vez sobre Base, E3–E6b y el límite del tren (opcional, ~25 min) → `sensibilidad_*.csv` |
| `graficos.py` | ✅ | 9 figuras PNG con colores UTEM → `resultados/0*_*.png` |
| `ejecutar_todo.py` | ✅ | Comando único: corre todo con semillas fijas y escribe `resultados/ejecucion.txt` |
| `docs/historial/prototipo_validacion.py` | histórico | Prototipo de la v1 (no se usa; se movió fuera de `src/` en el prompt #8) |

Cómo correr (desde la raíz): `pip install -r requirements.txt` y `python src/ejecutar_todo.py` (≈ 9 min con
12 núcleos; regenera todo `resultados/`). Las réplicas corren en paralelo (`SIM_PROCESOS` fija cuántos procesos).

### 5.2 Métricas

- Por nodo: λ efectiva, **ρ** (tiempo ocupado / tiempo-servidor disponible; en andenes, solo el tiempo con puertas
  abiertas), **L, Lq** (promedio en el tiempo, integrando la cantidad en el sistema), **W, Wq**.
- Por estación también **Wq p95** y Wq de quienes llegan en la hora peak.
- Por clase: tiempo en la red y **tiempo total hasta la salida del tren** (media, p95).
- Boletería: **Lq de la hora peak** (calibración) y máximo de fila.
- Por tren: pasajeros que suben y exceso sobre la capacidad.

### 5.3 Réplicas y semillas

30 réplicas por configuración, semilla = número de réplica (mismas semillas en todos los escenarios: números
aleatorios comunes, para que las diferencias entre escenarios no sean ruido). IC 95 % con t de Student.

### 5.4 Validación del modelo

M/M/3 (λ = 1,5; μ = 0,6; s = 3; ρ = 0,833), 10 réplicas de 10.000 min, contra Erlang C (`resultados/validacion_mm3.csv`):

| Indicador | Erlang C | CIW (± IC 95 %) | Error |
|---|---|---|---|
| ρ | 0,8333 | 0,8311 ± 0,0075 | −0,3 % |
| Wq (min) | 2,341 | 2,319 ± 0,172 | −0,9 % |
| W (min) | 4,008 | 3,982 ± 0,177 | −0,6 % |
| Lq | 3,511 | 3,478 ± 0,262 | −1,0 % |
| L | 6,011 | 5,971 ± 0,272 | −0,7 % |
| P(esperar) | 0,702 | 0,698 ± 0,014 | −0,7 % |

Todos los valores teóricos quedan dentro del IC 95 %: el simulador y la forma de medir están bien.

### 5.5 Trampas conocidas de CIW 3.2.7

`Schedule(numbers_of_servers, shift_end_dates)` (no `shifting_times`) · `Triangular(lower, mode, upper)` ·
matriz de ruteo en `float` · proteger promedios de nodos sin clientes · el `Schedule` se repite cíclicamente si
el último turno termina antes del fin de la simulación · `PoissonIntervals` sortea las llegadas al construirse
(la red se arma después de `ciw.seed`) · en Python ≥ 3.14 `ciw.Simulation` falla al copiar `PoissonIntervals`
(`cannot pickle 'itertools.cycle' object`): se usa la subclase `PoissonIntervalsCopiable`.

### 5.6 Resultados del caso base (30 réplicas, f = 4,0 %, g = 10 %)

| Estación | λ (pax/min) | Wq (min) | Wq p95 | Lq | Lq peak | ρ | ρ peak |
|---|---|---|---|---|---|---|---|
| Boletería R (s = 2) | 1,00 | **7,2 ± 1,5** | 16,3 | 7,2 | **9,6 ± 1,8** | 0,89 | **0,98** |
| Torniquetes R (s = 10) | 25,0 | 0,00 | 0,00 | 0,0 | 0,0 | 0,12 | 0,15 |
| Andén R (espera del tren) | 25,0 | 7,8 ± 1,1 | 26,1 | 195 | 244 | 0,29 | 0,29 |
| Torniquetes N (s = 6) | 36,5 | 0,00 | 0,00 | 0,0 | 0,0 | 0,27 | 0,35 |
| Andén N | 36,5 | 1,6 | 3,7 | 57 | 75 | 0,41 | 0,52 |

Tiempo total hasta la salida del tren: Rancagua con recarga **30,6 min** (p95 60), Rancagua sin recarga 20,5 (p95 47),
Nos 3,0 (p95 5,7). Tren de **19:40: 1.205 pasajeros quieren subir, caben 717, quedan ≈ 488 abajo (100 % de las
réplicas)**; el de 20:15 se llena (717) y arrastra al de 20:35. Ningún tren Nos supera su capacidad (máx. ≈ 320).

**Cuellos de botella:** (1) la **boletería** (ρ peak 0,98) para quien recarga; (2) la **capacidad del tren de 19:40**
y el hueco de 40 min, que dominan el tiempo de todos los pasajeros de Rancagua. Los torniquetes tienen holgura.

---

## 6. Pruebas de carga (límites máximos)

Ejecutado en los prompts #4 y #5 (`src/pruebas_carga.py`): multiplicador de demanda **m = 0,5 a 2,0 (paso 0,1)**
sobre λ_R y λ_N a la vez, **10 réplicas por punto**, para el caso base y E1–E6b. El rango de la v2 (1,0–3,0) se
cambió porque todo lo relevante pasa antes de ×1,2; en el prompt #5 se extendió de 0,8 a 0,5 porque el tren a
Rancagua ya fallaba en 0,8.

**Criterio de saturación** (un componente falla en m si se cumple la condición en el promedio de las réplicas):

| Componente | Satura si… | Justificación |
|---|---|---|
| Boletería | Wq > 10 min o Lq peak > 20 | Es más que la fila observada hoy (5–20): la espera hace perder el tren |
| Torniquetes | Wq > 0,5 min o ρ peak ≥ 0,95 | Un torniquete no debería tener fila; con ρ ≥ 0,95 cualquier ráfaga la forma |
| Trenes | ≥ 1 % de los pasajeros del servicio queda abajo | Dejar gente en el andén es falla de servicio aunque sea poca |

**Límite** = mayor m de la grilla sin falla en ese punto ni en ninguno menor ("< 0,5" si ya falla en 0,5; "> 2,0"
si nunca falla).

| Escenario | Boletería R | Torniquetes R | Trenes Rancagua | Torniquetes N | Trenes Nos |
|---|---|---|---|---|---|
| Base | 1,0 | > 2,0 | **0,6** (primero) | > 2,0 | > 2,0 |
| E1 / E2 | > 2,0 | > 2,0 | **0,6** (primero) | > 2,0 | > 2,0 |
| E3 | **1,0** (empate) | > 2,0 | **1,0** (empate) | > 2,0 | > 2,0 |
| E4 | > 2,0 | > 2,0 | **1,1** (primero) | > 2,0 | > 2,0 |
| E5 | > 2,0 | > 2,0 | **1,0** (primero) | > 2,0 | > 2,0 |
| E6a / E6b | > 2,0 | > 2,0 | **1,3** (primero) | > 2,0 | > 2,0 |

**Límite del tren en pax/min** (interpolando dónde el % abajo cruza 1 %; demanda actual 25,0 pax/min de media y
32,3 en el peak): Base **×0,62 = 15,5 pax/min (20,0 peak), 62 % de la actual**; E3 ×1,09 (27,3); E4 ×1,10 (27,5);
E6a ×1,39 (34,8); E6b ×1,38 (34,6). Cero pasajeros abajo: Base hasta ×0,5; E3 y E4 hasta ×0,9; E6 hasta ×1,2.

Resultado: lo primero que falla es el **tren a Rancagua** (el 19:40 ya recibe 715 pasajeros con ×0,6); la boletería
llega a Wq 13 min con ×1,1; torniquetes (ρ peak 0,29 R y 0,70 N con ×2,0) y trenes Nos no fallan en la grilla.
La expectativa de la v2 (boletería primero) no se cumplió: el itinerario es el cuello de botella principal.
Las pruebas 2–4 de la v2 (barrido de f, ventana corta, torniquetes Nos) quedan como sensibilidad opcional.

---

## 7. Mejoras y re-simulación

Escenarios finales (prompt #4; reemplazan la lista M1–M6 de la v2):

| Escenario | Cambio | Qué ataca | Costo de operación extra |
|---|---|---|---|
| Base | Situación actual | — | — |
| E1 | **4 boleterías** en punta (s = 4) | Fila de boletería | 2 boleteros media jornada |
| E2 | **Tarjeta bancaria** en el torniquete: f 4,0 % → 2,0 % (la mitad de quienes recargan lo hace con tarjeta y puede pagar directo) y g 10 % → 25 %; validación bancaria más lenta (2–7 s) | Fila de boletería, sin personal extra | Comisión 1,5 % sobre los viajes con tarjeta bancaria + campaña $10 M prorrateada en 250 días |
| E3 | **Salida a las 19:20** (tren simple, 717) | Hueco de 40 min en el peak y capacidad del 19:40 | 2 viajes × 82 km × costo por tren-km |
| E4 | E1 + E3 | Boletería + itinerario | Suma |
| E5 | E2 + E3 | Boletería + itinerario, sin personal extra | Suma |
| E6a | E4 + **unidad doble** (1.434 pax, 12 puertas) en 18:00, 19:20 y 20:15 | Trenes sobre capacidad con ×1,2 | 3 × 2 viajes × 82 km × 80 % del tren-km = $3,54 M/día sobre E4 |
| E6b | E4 + **salidas simples** 17:45, 19:10 y 20:00 | Trenes sobre capacidad con ×1,2 y frecuencia | 3 × 2 viajes × 82 km × tren-km = $4,43 M/día sobre E4 |

**E6 (prompt #5)** busca que con ×1,2 ningún tren quede sobre capacidad. Variantes probadas sobre E4 con ×1,2
(30 réplicas): dobles en 19:20 y 20:15 → el 18:00 sigue sobre 717 (≈ 743, 93 % de las réplicas, 27 abajo);
dobles en 18:00, 19:20 y 20:15 (**E6a**) → 0 abajo; dobles en 18:00 y 19:20 + salida 20:00 → 0 abajo, pero más caro
que E6a; salidas 17:45, 19:10 y 20:00 (**E6b**) → 0 abajo y tiempo total 8,3 min; dobles en 18:00, 19:20, 19:40 y
20:15 → 0 abajo, sobra. Resultado económico con ×1,2: E6a y E6b quedan ≈ $3,25 M/día sobre E4 en costo total (el
tiempo ahorrado no paga la capacidad): E6 es una decisión de nivel de servicio para cuando la demanda pase de ×1,1.

Cada escenario se corre con demanda **×1,0 y ×1,2**. Justificación del ×1,2: 29.070 (jul-2025) → 30.670
(abr-2026) = +5,5 % en 9 meses ≈ **+7,4 % anual**; a ese ritmo la demanda sube 20 % en ~2,5 años.

Para cada escenario: tabla antes/después (Wq boletería, Lq peak, tiempo total medio y p95, pax del 19:40, ρ),
nuevo límite de demanda m y costo total (sección 8.5). La conclusión es el escenario recomendado con números.

---

## 8. Dimensión económica (día hábil completo, servicio Rancagua)

### 8.1 Tarifa efectiva

**Tarifas Rancagua [A]:** generales desde Estación Central (app EFE), con tres tramos de precio. Estudiante fija por
tramo; adulto mayor $1.590 a Rancagua; discapacidad paga general.

| Tramo (destinos) | Peso [S] | General alta / baja [A] | Estudiante [A] | Adulto mayor |
|---|---|---|---|---|
| 1: San Bernardo (13 min) | 15 % | 1.360 / 1.230 | 710 | 655 [C] |
| 2: Buin Zoo, Buin, Linderos, Paine, Hospital (24–43 min) | 30 % | 2.040 / 1.900 | 1.060 | 983 [C] |
| 3: Mostazal, Graneros, Rancagua (54–70 min) | 55 % | 3.300 / 2.920 | 1.750 | 1.590 [A] |

Adulto mayor de los tramos 1 y 2 sin dato: [C] proporcional a la general alta (1.590 × tarifa del tramo / 3.300).

Mezcla por tipo [S]: general 67 %, estudiante 20 %, adulto mayor 8 %, discapacidad 5 % (paga general). Justificación:
la mayoría viaja por trabajo; los estudiantes son un grupo grande de los que van a universidades de Santiago; el
adulto mayor viaja menos en punta. Pasajeros en horario alto: **65 %** [S] (los viajes por trabajo se concentran en
las salidas de horario alto: 14 de las 28 salidas al sur).

**Resultado [C]** (`parametros.tarifa_efectiva_rancagua()`): tarifa media en horario alto ≈ $2.273, en bajo ≈ $2.078
→ **tarifa efectiva ≈ $2.205** (antes, con tarifas de tramo estimadas, $2.185). Sensibilidad: ±10 % en la mezcla.

**Nos [A]+[S]:** punta bip! $895, estudiante $260; mezcla 80 % general / 20 % estudiante → **≈ $768** por viaje en
punta (sin tarifa de adulto mayor en la fuente: se asume que paga general). El Nos no se evalúa económicamente
completo (las mejoras no lo tocan); entra en el costo de espera.

### 8.2 Ingresos diarios

30.000 pax/día × $2.205 ≈ **$66,2 M/día**. Con ×1,2: ≈ $79,4 M/día.

### 8.3 Costos diarios [S] (todos sensibilizados)

| Ítem | Cuenta | $/día |
|---|---|---|
| Trenes | 56 viajes × 82 km = 4.592 tren-km × $9.000/tren-km (energía, conductor, mantención; sin infraestructura) | ≈ 41,3 M |
| Personal | ~24 boleteros (2 en Alameda + 1 por estación, 2 turnos) y ~60 de estación, guardias y supervisión; costo empresa $1,1–1,2 M/mes / 30 | ≈ 3,3 M |
| Equipos | ~50 torniquetes y ~30 puestos de boletería: amortización a 10 años + mantención 10 %/año | ≈ 0,4 M |
| **Total** | | **≈ 45,0 M** |

**Margen diario provisional ≈ $21,2 M (~32 %).** Punto de equilibrio: el margen se anula con ~$13.600/tren-km;
se muestra en la presentación para defender el supuesto de $9.000. Nota de defensa: EFE como empresa recibe
transferencias del Estado; aquí se evalúa el **margen operativo del servicio**, no la empresa completa.

### 8.4 Costo extra de cada mejora

- E1: 2 boleteros media jornada ≈ $1,1 M/mes → ≈ $37.000/día (las 4 boleterías ya existen).
- E2: comisión 1,5 % sobre los viajes con tarjeta bancaria (10 % → 25 % de 30.000 pax) ≈ $149.000/día extra + campaña
  $10 M / 250 días = $40.000/día.
- E3: 2 × 82 km × $9.000 ≈ $1,48 M/día (el viaje de 19:20 y su regreso). Sin demanda nueva (supuesto conservador).
- E6a: unidad acoplada en 3 salidas × 2 viajes × 82 km × 80 % × $9.000 ≈ $3,54 M/día sobre E4 [S: no hace falta otro
  maquinista; hay unidades de reserva y el andén admite trenes dobles].
- E6b: 3 salidas × 2 viajes × 82 km × $9.000 ≈ $4,43 M/día sobre E4.

Resultado (`src/economia.py`, millones de $ por día, demanda actual): ingresos 66,15; operación base 45,03; **margen
base 21,1 (31,9 %)**. Δ costo total vs base: E1 −0,03 · E2 +0,02 · E3 −0,56 · **E4 −0,59** · E5 −0,45. Con ×1,2: E4 −2,31.
E6a +2,94 · E6b +3,09; con ×1,2: E6a +0,95 · E6b +0,94 (≈ $3,25 M/día sobre E4).
Punto de equilibrio del costo por tren-km: $13.600 (base), $13.100 (E3/E4), $12.100 (E6a) y $11.900 (E6b).

### 8.5 Costo total por escenario

**Costo total = costo de operación diario + costo de la espera**, con costo de espera = Σ pasajeros de la punta ×
tiempo total medio (simulado) × valor del tiempo (~$3.000/h [S]; fuente a citar: MDSF, Precios Sociales 2025, Tabla 2.1). La espera de la mañana se toma como
despreciable (observado). Se muestran el margen diario y cuánto cambia con cada mejora, y el costo total para
elegir. Si M3 no se paga con la espera ahorrada, se defiende por capacidad (sección 4.4).

**Umbral del valor del tiempo [C]** (barrido sobre los resultados de `escenarios_resumen.csv`, sin re-simular):
E4 es el de menor costo total entre $2.170 y $17.790/h con ×1,0 (y entre $1.220 y $11.270/h con ×1,2). Bajo
$2.170/h gana E1 y bajo $1.720/h la base. Desde el supuesto de $3.000/h, el valor del tiempo tendría que bajar un 28 % para cambiar la recomendación.
La simulación de la sección 8.6 lo confirma: con $2.000/h E4 cuesta $0,11 M/día más que hoy (y gana E1, que la
re-simulación no incluye porque no toca el itinerario), y con $5.000/h sigue E4, con un ahorro de $2,00 M/día
frente a hoy. Con ×1,2 manda E6a en ambos casos.

### 8.6 Sensibilidad de los supuestos de colas [C]

`src/sensibilidad.py` mueve un supuesto [S] a la vez y deja los demás en su valor actual. Los rangos son: *g* 5–20 %,
validación ±50 %, torniquetes del Nos 4–8, puertas 4–8, perfil de demanda más plano (peak 1,11 × la media) o más
marcado (1,57 ×) con la misma demanda total, *f* 3–5 % y valor del tiempo $2.000–$5.000/h. Simula Base, E3, E4, E5,
E6a y E6b (×1,0 y ×1,2, 30 réplicas) y el límite del tren de hoy y de E4 (10 réplicas por punto). Son ≈ 6.500
réplicas: 25 min con `SIM_PROCESOS=6`. Guarda un punto de control por variante, así que una corrida cortada sigue
desde donde quedó.

| Pregunta | Resultado |
|---|---|
| ¿Cambia el cuello de botella? | **No**, con ningún supuesto. Siempre es el tren a Rancagua (índice 22–26 hoy; 5–13 en E4 con ×1,2). La boletería, segunda, pasa su umbral con *f* = 5 % (Wq 20,5 min) o con el peak más marcado (12,5 min). |
| ¿Cambia el límite del tren? | **Solo con el perfil de demanda:** hoy 0,52–0,67 (0,62 actual); con E4 0,87–0,98 (1,10 actual). Con otro perfil, E4 deja abajo 1,6–3,3 % ya con ×1,0. *g* lo mueve a 1,06–1,08 (dentro de la tolerancia de 0,05). |
| ¿Cambia el ranking por costo total? | El primer lugar solo cambia con *f* = 3 % (E3) y con $2.000/h (E1; entre los 6 re-simulados, la base). Los demás cambios son intercambios entre E3 y E5 o entre E6a y E6b, separados por menos de $0,15 M/día. |
| ¿Cambia la recomendación? | Con ×1,2, **E6a no cambia con ningún supuesto**. Hoy, E4 cambia a E3 si *f* < ≈ 3,4 % (la salida de 19:20 se mantiene, sin los boleteros extra) y a E1 si el tiempo vale < $2.170/h (a la base, bajo $1.720/h). |

**Conclusión:** importan el **perfil de demanda** (límite del tren y momento de pasar a E6a), *f* (E3 o E4) y el
valor del tiempo (si la salida de 19:20 se paga en costo total). No importan, en el rango probado, la validación,
los torniquetes del Nos, las puertas por tren ni *g*. El dato de terreno más útil es un conteo de pasajeros por
media hora en la punta (sección 9).

---

## 9. Datos del integrante que viaja a diario

Respondidos (prompt #3): tren a Rancagua **simple de 3 coches (717)** · Nos **doble** · **2 vías** (a veces 3), con
ventanas que se pueden traslapar · se **espera dentro del andén**, sin ráfagas en torniquetes · **descenso y
ventilación** antes de subir · **tarifas generales por tramo**.

Pendientes (mejoran la defensa, no bloquean):
1. Cantidad de **torniquetes del Tren Nos** (supuesto 6) y confirmar ~10 en Rancagua.
2. **Puertas** por tren (supuesto 6 en Rancagua y 8 en el Nos doble).
3. Cronometrar ~20 recargas en boletería y ~20 validaciones en torniquete (efectivo, tarjeta, bancaria).
4. Anotar el largo de la fila de boletería y la hora de apertura de puertas en varios días (valida la calibración y D_k).
5. Proporción aproximada de gente pagando con tarjeta bancaria (supuesto 10 %).
6. Ver si de verdad el 19:40 deja gente abajo (la simulación dice que sí, ~480 pasajeros).

---

## 10. Entregables (rúbrica 4)

```
trabajo-2-efe/
├── README.md                     instalar y correr (pip install -r requirements.txt; python src/ejecutar_todo.py)
├── requirements.txt              ciw==3.2.7
├── src/                          código (sección 5.1)
├── resultados/                   CSV y gráficos generados
├── prompts/registro-prompts.md   cada prompt con fecha, etapa, qué hizo el agente y decisiones
├── docs/historial/               traspaso y prototipo de la v1 (citados en el registro)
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

Preguntas que hay que poder responder: ¿de dónde sale λ?, ¿por qué 4 % en boletería (y no el 3 % de la fórmula)?,
¿por qué triangular?, ¿por qué la ventana es aleatoria?, ¿por qué no M/M/s?, ¿cuántas réplicas y por qué?, ¿la
salida de 19:20 se paga?, ¿qué pasa si el costo por tren-km es mayor?

## 12. Próximos pasos

| Paso | Tarea |
|---|---|
| 1 | Confirmar con el profesor la fecha de entrega y presentación |
| 2 | ✅ Integrante: datos principales de la sección 9 |
| 3 | ✅ Código: parámetros, modelo, simulación, validación M/M/3 |
| 4 | ✅ Calibración de f (4,0 %), caso base con 30 réplicas |
| 5 | ✅ Pruebas de carga, comparación con fórmulas, escenarios ×1,0 y ×1,2, economía |
| 6 | ✅ Gráficos, comando único, README |
| 6b | ✅ Límite del tren en pax/min (×0,5–×0,8), escenario E6, revisión de idioma |
| 6c | ✅ Sensibilidad de supuestos [S] ejecutada (README 7.6, sección 8.6): las conclusiones resisten; importan el perfil de demanda, *f* y el valor del tiempo |
| 6d | ✅ Repositorio listo para entregar: archivos históricos en `docs/historial/`, README contrastado con los CSV y con tabla de cumplimiento, registro #1–#8, reproducibilidad en clon limpio |
| 7 | ✅ Presentación UTEM (17 láminas, `presentacion/Trabajo2_EFE_Alameda.pptx`) y guion por lámina; ⏳ falta ensayar |
| 8 | Opcional: datos de terreno de la sección 9 para afinar supuestos |
| 9 | ✅ Revisión final contra la rúbrica (prompt #10 del registro); ✅ repositorio público desde el 10-dic (comprobado sin sesión: página, archivos y clon) |
