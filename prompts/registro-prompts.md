# Registro de prompts — Trabajo 2 INFB8091

Registro del trabajo con el agente de codificación, prompt por prompt, para la trazabilidad que pide la rúbrica
(criterio 4). Cada entrada tiene el prompt textual, qué hizo el agente, los errores encontrados y cómo se
corrigieron, las decisiones y los archivos que cambió.

- **Agente:** Claude Code, de Anthropic.
  - Prompt #1: sesión en la nube, rama `claude/desempenio-sistemas-ufrn9y`.
  - Desde el prompt #2: app de escritorio sobre el repositorio local `trabajo-2-efe`, rama `main`. Cada commit del
    agente lo firma con `Co-Authored-By`.
- **Modelo y esfuerzo:** todos los prompts (#1–#10) se ejecutaron con el modelo **Claude Opus 5.5 en esfuerzo
  medio**. Cada entrada lo indica en su línea **Modelo**.
- **Por qué este agente:** trabaja directo sobre el repositorio, ejecuta Python/CIW para validar y commitea cada paso.
- **Cómo se trabaja:** el grupo prepara cada prompt en `prompts/plan-prompts.md` y lo entrega completo. El agente lo
  ejecuta y lo registra aquí, y se commitea junto con los cambios que produjo (sin push hasta la entrega). Los
  archivos de las primeras etapas que ya no se usan (`TRASPASO.md`, `prototipo_validacion.py`) están en
  `docs/historial/`.

**Criterio de registro:** solo se registran los prompts de trabajo que el grupo prepara y entrega completos al
agente, como los #1–#10: una lista ordenada de instrucciones que hace avanzar una etapa del trabajo. La conversación
de coordinación con el agente (revisar el estado, correcciones menores, verificar, instalar herramientas, consultas
cortas) no se registra. Los próximos prompts están planificados en `prompts/plan-prompts.md`.

| # | Fecha | Etapa | Resumen |
|---|---|---|---|
| 1 | 2026-12-01 | Planificación | Plan del trabajo y prototipo CIW |
| 2 | 2026-12-08 | Rediseño del modelo | PLAN.md v2: se suma el tren a Rancagua, datos observados, demanda, calibración y economía de día completo |
| 3 | 2026-12-08 | Implementación y caso base | Código CIW (parámetros, modelo, simulación), validación M/M/3, calibración de la boletería (f = 4,0 %) y caso base con 30 réplicas |
| 4 | 2026-12-08 | Pruebas de carga, mejoras y economía | Límites de carga, M/M/2 vs simulación, escenarios E1–E5 (×1,0 y ×1,2), economía, gráficos UTEM, comando único y README; recomienda E4 |
| 5 | 2026-12-08 | Ajustes finales | Límite del tren en pax/min (prueba de carga desde ×0,5), escenario E6 (unidad doble o salidas extra) con su economía, revisión de idioma; recomienda E4 hoy y E6a al crecer la demanda |
| 6 | 2026-12-09 | Sensibilidad de supuestos | `sensibilidad.py` (un supuesto [S] a la vez) y gráfico tornado programados; umbral del valor del tiempo (E4 conviene desde $2.170/h). La simulación completa no se pudo ejecutar: el equipo se apagó por exigencia de CPU |
| 7 | 2026-12-09 | Ejecución de la sensibilidad | Corrida completa (25 min, con punto de control), tornado rehecho y resultados en README/PLAN/`parametros.py`: el cuello y E6a con ×1,2 no cambian; importan el perfil de demanda, *f* y el valor del tiempo |
| 8 | 2026-12-09 | Repositorio limpio y trazabilidad | Archivos históricos a `docs/historial/`, README contrastado con los CSV (3 correcciones), tabla de cumplimiento, registro completo y clon limpio con 30 de 31 archivos idénticos |
| 9 | 2026-12-10 | Presentación UTEM y guion de defensa | 18 láminas .pptx con identidad visual UTEM 2026 (colores, Calibri y logo extraídos del manual), 9 por integrante con notas del orador; guion de defensa con 29 preguntas |
| 10 | 2026-12-10 | Revisión final contra la rúbrica | Nivel por criterio, ajustes de la presentación editada a mano (17 láminas), enlace a la presentación en el README, sensibilidad a la tarifa; el repositorio es privado y falta darle acceso al profesor |

---

## 1 · 2026-12-01 · Planificación

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> hola dentro de esta misma rama quiero que me ayudes a planificar y ver el trabajo para hacerlo sobre EFE trenes
> en chile, tomando en cuenta estos dos archivos e imagen, todo siguiendo la rubrica con tal de que todo salga bien

Adjuntos: enunciado (`Trabajo_2 Semestre 2 - 2026.docx.pdf`), rúbrica (`Rubrica_Trabajo_2_INFB8091_2026.docx.pdf`)
y captura del aula virtual con las fechas (entrega jueves 3-dic 23:59; presentaciones jueves 3 y viernes 4).

**Qué hizo el agente:**
1. Leyó el enunciado y la rúbrica y extrajo requisitos (≥2 colas en serie, ≥1 cola con s≥3, no resoluble con
   fórmulas, justificación de parámetros, pruebas de carga, mejoras + re-simulación, dimensión económica).
2. Propuso el caso: Tren Nos, Estación Alameda, punta tarde. Red: tótems de carga (s=3) → torniquetes (s=4) →
   andén con tren como servidor intermitente (`ciw.Schedule`).
3. Instaló CIW 3.2.7 y armó un prototipo para validar que los parámetros den un sistema estable en el caso base
   y que se sature al subir λ.

**Errores encontrados y corregidos** (API de CIW 3.2.7):
- `ciw.Schedule` usa `shift_end_dates`, no `shifting_times`.
- `Triangular(lower, mode, upper)`: el orden de los argumentos estaba mal.
- La matriz de ruteo debe ser de `float` (`0.0`, `1.0`), no enteros.
- Primer intento con 20 % de pasajeros a tótems y atención media de 48 s → tótems saturados ya con λ=30.
  Se ajustó a 10 % y media de ~34 s (más realista: la mayoría llega con saldo en la bip).

**Resultado:** con λ=45 pax/min el sistema es estable; los tótems se saturan cerca de λ≈50 (cuello de botella) y
los torniquetes cerca de λ≈65.

**Decisiones:**
- Caso: Tren Nos en Estación Alameda, punta tarde.
- El tren se modela como un servidor intermitente (`ciw.Schedule`): las puertas atienden solo mientras está en
  el andén.
- Solo el 10 % de los pasajeros pasa por los tótems (la mayoría llega con saldo).

**Archivos:** `PLAN.md`, `src/prototipo_validacion.py` (desde el prompt #8 en `docs/historial/`), `requirements.txt`,
`prompts/registro-prompts.md`.

---

## 2 · 2026-12-08 · Rediseño del modelo (solo plan, sin código)

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> Continuamos el Trabajo 2 de Desempeño de Sistemas (UTEM). Lee TRASPASO.md, PLAN.md, CLAUDE.md, la carpeta enunciado/ y prompts/registro-prompts.md. Antes de programar, actualiza PLAN.md con estos cambios de diseño y justifícalos. Distingue en el plan qué dato viene de fuentes públicas, qué dato viene de la app oficial de EFE y qué dato viene de observación directa de un integrante del grupo, que viaja a diario entre Rancagua y Alameda.
>
> 1. Alcance. Además del Tren Nos, incluir el tren Alameda–Rancagua. Los dos salen de Estación Alameda.
>
> * El modelo representa un día hábil (lunes a viernes). Los fines de semana tienen otros horarios y quedan fuera del alcance.
> * La simulación de colas cubre la punta de la tarde, de 17:30 a 20:30, con calentamiento desde las 17:00. Es cuando se forman filas; en la mañana casi no hay (observado).
> * Llegadas Poisson no homogéneas por bloques de 30 min (PoissonIntervals), con peak entre 18:30 y 19:30.
> * La evaluación económica usa el día completo (ver punto 10).
>
> 2. Accesos separados (observado). Nos y Rancagua tienen accesos, torniquetes y tarjetas distintas. Nos acepta bip! y pase escolar. Rancagua usa su propia tarjeta (con tarjetas especiales para estudiante y adulto mayor) y desde mayo 2026 también tarjeta bancaria. Dos clases de pasajero:
>
> * Rancagua: [boletería, solo una fracción] → torniquetes Rancagua → andén Rancagua.
> * Nos: torniquetes Nos → andén Nos.
>
> 3. Boleterías Rancagua (observado). No son tótems automáticos: son boleterías con persona, donde se carga con efectivo o tarjeta.
>
> * En Alameda hay 4, pero en la práctica atienden 2 (s=2 en el caso base).
> * En la tarde la fila tiene entre 5 y 20 personas, según cuánto falta para la salida del tren. En la mañana casi no hay fila.
> * Una recarga demora menos de 5 min, menos con efectivo y más con tarjeta: usar Triangular(0,5, 1, 4) min.
> * Calibrar la fracción de pasajeros que pasa por boletería para que en la hora peak la cola promedio (Lq) quede entre 5 y 20 personas, igual a lo observado. Justificar el valor obtenido.
>
> 4. Torniquetes.
>
> * Acceso al tren a Rancagua en Alameda: unos 10 (observado, aproximado). Esta es la cola con s ≥ 3.
> * Acceso al Tren Nos: tomar una cantidad de fuentes públicas o dejarla como supuesto declarado.
> * Tiempo de validación triangular de pocos segundos.
>
> 5. Trenes a Rancagua (app EFE, lunes a viernes).
>
> * Salidas desde Alameda en la ventana: 17:05 y 17:30 (tarifa baja, $2.920); 18:00, 18:20, 18:30, 18:45, 19:00, 19:40, 20:15 y 20:35 (tarifa alta, $3.300). Los intervalos son irregulares, de 10 a 40 min, y el más largo (19:00–19:40) cae en el peak.
> * En el mismo rango llegan a Alameda desde Rancagua solo 5 trenes (18:00, 19:15, 19:30, 20:05 y 20:50). Por eso varios trenes salen desde cocheras y la ventana de puertas no se deduce del itinerario.
> * Ventana de puertas abiertas (observado): normalmente se abren unos 15–20 min antes de salir, pero los atrasos son frecuentes y a veces el tren llega casi a la hora. Modelarla como aleatoria por tren, por ejemplo Triangular(2, 15, 25) min.
> * Si dos trenes tienen las puertas abiertas a la vez, el pasajero sube al que sale primero. La ventana de un tren no empieza antes de la salida del tren anterior.
> * Implementarlo con un ciw.Schedule generado por réplica que cubra toda la simulación, sin repetirse de forma cíclica.
> * Medir el tiempo total del pasajero hasta la salida de su tren, no solo hasta que sube.
>
> 6. Tren Nos. Cada 6 min en punta (fuente EFE), con puertas abiertas unos 2 min antes de salir.
> 7. Demanda (fuentes). Récord Rancagua–Alameda de 30.670 pax/día (6-abr-2026). EFE Central movió 14,47 M pasajeros en el 1er semestre 2025. Estimar λ de cada servicio para la punta en Alameda, dejar explícita la cuenta y comprobar que los pasajeros por tren no superen la capacidad.
> 8. Tarifas Rancagua (app EFE).
>
> * Alameda–Rancagua: general $3.300 en horario alto y $2.920 en bajo; estudiante $1.750 fijo; adulto mayor $1.590; discapacidad paga general.
> * Tramos intermedios más baratos. Ejemplos con tarifa estudiante: San Bernardo $710; Buin, Paine y Hospital $1.060; Mostazal $1.750.
> * Calcular una tarifa efectiva promedio con una mezcla explícita de tipo de pasajero y destino, y justificarla.
> * Nos: tarifa punta bip! $895 (estudiante $260); también calcular su tarifa efectiva.
>
> 9. Mejoras a evaluar.
>
> * Abrir las 4 boleterías en punta.
> * Fomentar el pago con tarjeta bancaria directo en el torniquete, para que menos gente pase por boletería.
> * Agregar una salida a Rancagua a las 19:20, que cubre el hueco de 40 min en el peak.
> * Combinaciones.
> * Evaluar todo también con crecimiento de demanda ×1,2: Rancagua pasó de 29.070 pax/día en jul-2025 a 30.670 en abr-2026.
>
> 10. Economía (día hábil completo, itinerario de la app EFE). El servicio tiene 28 salidas diarias por sentido.
>
> * Alameda → Rancagua: alta 06:10, 07:20, 07:45, 08:15, 08:30, 08:50 y 18:00–20:35; baja de 09:15 a 17:30 y 21:20.
> * Rancagua → Alameda: alta 05:40–08:05 y 18:05–20:35; baja 09:00–16:50.
> * Ingresos diarios: con ~30.000 pax/día, repartidos entre horario alto y bajo y por tipo de pasajero.
> * Costos diarios:
>    * trenes: 56 viajes × ~82 km × costo por tren-km;
>    * personal, incluidos los boleteros;
>    * equipos (amortización y mantención).
> * Mostrar el margen diario y cuánto cambia con cada mejora.
> * El costo total de cada escenario = operación + costo de la espera (valor del tiempo) medido en la simulación de la punta.
>
> No escribas el código todavía. Solo actualiza PLAN.md y registra este prompt en prompts/registro-prompts.md. No hagas push.

**Qué hizo el agente:**
1. Leyó `TRASPASO.md`, `PLAN.md` (v1), `CLAUDE.md`, el enunciado, la rúbrica, el registro y el prototipo.
2. Buscó en la web datos públicos de apoyo: capacidad del tren Nos (512 pax, Alstom 2025), capacidad de los trenes
   nuevos a Rancagua (717 pax), cantidad de torniquetes del Nos (no hay cifra pública → supuesto declarado de 6) y el
   valor social del tiempo del MDSF (no apareció la cifra 2025 → queda “por verificar”).
3. Hizo las cuentas fuera del repositorio (programa auxiliar de borrador, no es código del trabajo): λ de cada servicio desde
   las cifras públicas, perfil por bloques, pasajeros por tren, aproximación M/G/2 para el valor inicial de la
   fracción que pasa por boletería, tarifa efectiva, ingresos, costos y crecimiento anual de la demanda.
4. Reescribió `PLAN.md` como versión 2: tabla de cambios con su justificación, tabla de origen de cada dato con
   etiquetas [P] pública, [A] app EFE, [O] observación del integrante, [S] supuesto y [C] calculado; red de 5 nodos
   y 4 clases; cuentas de λ; calibración; itinerario y ventana de puertas con `ciw.Schedule` por réplica; métricas;
   pruebas de carga; 6 escenarios de mejora con ×1,0 y ×1,2; economía de día hábil completo; lista de datos que el
   integrante debe confirmar en terreno.

**Decisiones y hallazgos:**
- λ_R ≈ 25 pax/min promedio (4.500 pax en 17:30–20:30; 32,3 en el peak) y λ_N ≈ 36,5 (≈ 6.600 pax; 47,2 en el peak).
  Los porcentajes de sentido, estación y punta son supuestos declarados que se sensibilizan.
- **Chequeo de capacidad:** el tren de 19:40 junta ≈ 1.200 pasajeros (40 min de peak): no cabe en una unidad de 717 y
  exige doble unidad; con demanda ×1,2 (≈ 1.440) supera incluso la doble. Esto le da a la salida de 19:20 un
  argumento de capacidad además del de espera. Queda por confirmar en terreno si en punta corren trenes dobles.
- Fracción que pasa por boletería: valor inicial **≈ 3 %** (M/G/2 con ρ ≈ 0,90–0,97 da Lq ≈ 5–18); se calibra en la
  simulación barriendo 2–5 % hasta que el Lq del peak quede cerca de 10.
- La regla “sube al que sale primero” queda garantizada al construir ventanas que no se traslapan
  (`abre_k = max(salida_k − D_k, salida_{k−1})`).
- Tarifa efectiva Rancagua provisional ≈ $2.185 (faltan las tarifas generales de tramos intermedios, que se piden a la
  app); Nos ≈ $768. Margen diario provisional ≈ $20,5 M con $9.000/tren-km; punto de equilibrio ≈ $13.500/tren-km.
- Crecimiento observado: +5,5 % en 9 meses ≈ +7,4 % anual → ×1,2 en ~2,5 años (justifica el escenario ×1,2).
- Pregunta abierta para el integrante: si se puede esperar en el andén de Rancagua antes de que abran las puertas;
  si no, la cola de torniquetes llega en ráfagas y cambia el modelo.
- Sin código y sin push, como pidió el prompt.

**Errores:** ninguno. Fue una iteración solo de plan, sin código. Las cuentas se revisaron en la simulación del
prompt #3, donde la fracción inicial de 3 % para la boletería se recalibró a 4,0 %.

**Archivos:** `PLAN.md`, `prompts/registro-prompts.md`.

---

## 3 · 2026-12-08 · Implementación de la simulación y caso base

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> Implementa el código de la simulación según PLAN.md (v2). Usa CIW 3.2.7.
>
> Respuestas del integrante a la sección 9 del plan (observado):
>
> Tren a Rancagua: es una sola unidad grande de 3 coches, o sea un tren simple. Usar la capacidad de 717 pasajeros (fuente Radio Agricultura, ya citada). El Tren Nos corre con dos unidades chicas acopladas (doble).
> Vías: en Alameda el servicio a Rancagua usa 2 vías, a veces 3. Por eso puede haber dos trenes con las puertas abiertas al mismo tiempo; se mantiene la regla de que el pasajero sube al que sale primero.
> Andén:
> El pasajero valida la tarjeta en el torniquete al entrar (el cobro final por distancia se hace al validar en la estación de destino) y espera dentro del andén. Las llegadas a los torniquetes no van en ráfagas.
> Cuando el tren llega, primero baja la gente que viene de Rancagua y el tren se ventila unos minutos; recién después se puede subir, hasta la hora de salida.
> Incluir ese tiempo de descenso y ventilación dentro de la ventana de puertas abiertas (por ejemplo, restar 2 a 4 min a la ventana).
> Tarifas generales desde Estación Central (app EFE), horario alto / bajo:
>
> | Destino | Alta | Baja | Tiempo |
> |---|---|---|---|
> | San Bernardo | $1.360 | $1.230 | 13 min |
> | Buin Zoo | $2.040 | $1.900 | 24 min |
> | Buin | $2.040 | $1.900 | 27 min |
> | Linderos | $2.040 | $1.900 | 32 min |
> | Paine | $2.040 | $1.900 | 37 min |
> | Hospital | $2.040 | $1.900 | 43 min |
> | San Francisco de Mostazal | $3.300 | $2.920 | 54 min |
> | Graneros | $3.300 | $2.920 | 61 min |
> | Rancagua | $3.300 | $2.920 | 70 min |
>
> Hay tres tramos de precio: hasta San Bernardo, de Buin Zoo a Hospital, y de Mostazal a Rancagua. Usarlos para recalcular la tarifa efectiva promedio en lugar de las tarifas estimadas, y actualizar PLAN.md.
>
> Valor social del tiempo: mantener el supuesto actual, marcado como [S]. La fuente a citar es MDSF, Precios Sociales 2025, Tabla 2.1.
>
> Qué programar (en src/, todo comentado en español):
>
> parametros.py: todos los parámetros en un solo lugar, cada uno con su etiqueta de origen ([P], [A], [O], [S], [C]) y su justificación.
> modelo.py: la red CIW del plan, con 5 nodos, las clases de pasajero, llegadas PoissonIntervals, servicio triangular y el ciw.Schedule de los trenes a Rancagua generado por réplica.
> simulacion.py: corre N réplicas con semillas fijas y calcula, por estación y por clase de pasajero:
> λ efectiva, W, Wq (media y percentil 95), L, Lq y ρ (promedio y hora peak);
> el tiempo total hasta la salida del tren;
> pasajeros por tren comparados con la capacidad;
> intervalos de confianza del 95%.
> Calibración: ajusta la fracción que pasa por boletería hasta que el Lq de la boletería en la hora peak quede cerca de 10 personas (se observan entre 5 y 20). Deja el valor final en parametros.py y explica cómo se obtuvo.
> validacion_mm3.py: simula un M/M/3 simple en CIW, compáralo con la fórmula de Erlang C (ρ, Wq, W, Lq, L) y guarda la tabla en resultados/. Sirve para demostrar que el simulador mide bien.
> Un script que corra el caso base con 30 réplicas y guarde tablas CSV en resultados/.
>
> Después de programar: ejecuta la validación y el caso base y muéstrame los resultados en una tabla: dónde está el cuello de botella, el Lq de la boletería, cuántos pasajeros suben a cada tren y si alguno supera la capacidad. Corrige los errores que aparezcan, actualiza requirements.txt y registra este prompt en el registro, incluidos los errores corregidos. Commitea sin hacer push.
>
> Todavía no hagas pruebas de carga, mejoras, economía ni gráficos: eso va en el siguiente prompt.

**Qué hizo el agente:**
1. Creó un entorno virtual (`.venv`, ignorado por git) con CIW 3.2.7 y revisó en el código fuente de CIW las firmas
   de `PoissonIntervals`, `Schedule` y `create_network`, y cómo funcionan por dentro (cuándo sortea las llegadas,
   cómo repite el `Schedule`).
2. Escribió en `src/`:
   - `parametros.py`: todos los parámetros con etiqueta [P]/[A]/[O]/[S]/[C], las cuentas de demanda, las tarifas
     por tramo y `config_base()` para que los escenarios del próximo prompt modifiquen una copia.
   - `modelo.py`: ventanas de puertas por réplica (2 vías, descenso y ventilación, ventana mínima de 1 min),
     `ciw.Schedule` no cíclico de los andenes y la red de 5 nodos y 4 clases (Recarga, TarjetaEFE, Bancaria, Nos).
   - `simulacion.py`: réplicas con semillas fijas, λ efectiva, W, Wq (media y p95), L, Lq y ρ (ventana y hora
     peak) por estación y por clase, asignación de pasajeros a trenes con capacidad, tiempo total hasta la salida
     del tren, IC 95 % con t de Student y guardado de CSV.
   - `validacion_mm3.py`, `calibrar.py` y `caso_base.py`.
3. Corrió la validación, la calibración y el caso base; actualizó `PLAN.md` (v2.1: datos confirmados, tarifas por
   tramo, regla de subida, calibración, validación y resultados del caso base) y `requirements.txt`.

**Errores encontrados y corregidos:**
- **CIW 3.2.7 + Python 3.15:** `ciw.Simulation` falla con `TypeError: cannot pickle 'itertools.cycle' object`. CIW
  copia (`deepcopy`) las distribuciones de llegada y `PoissonIntervals` guarda su secuencia en un `itertools.cycle`,
  que desde Python 3.14 no se puede copiar. Solución: subclase `PoissonIntervalsCopiable` que muestrea igual y
  recorre la secuencia con un índice. Solo había Python 3.15 instalado, así que se corrigió en el código en vez de
  cambiar de versión.
- **`PoissonIntervals` sortea las llegadas al construirse:** la red se arma después de `ciw.seed()` en cada réplica;
  si no, todas las réplicas tendrían las mismas llegadas.
- **Números aleatorios comunes:** las ventanas de puertas se sortean con un generador por tren (semilla de la
  réplica + hora de salida). Con un solo generador, agregar la salida de 19:20 en un escenario cambiaría los
  sorteos de todos los trenes siguientes y la comparación tendría ruido.
- **107 pasajeros “sin tren” y trenes con cargas imposibles (hasta 1.541 en el de 20:35):** la primera versión
  asignaba cada pasajero al tren según la hora en que CIW registraba su subida, y el `Schedule` abría las puertas
  de todos los trenes abiertos. Cuando un tren llegaba muy atrasado (ventana de ~2,6 min), las 6 puertas solo
  alcanzaban a subir ~520 personas; el resto “subía” al tren de la otra vía, que sale después, y en cascada se
  llenaba hasta el de 21:20. Corrección: (a) el `Schedule` del andén abre solo las puertas del **próximo tren en
  salir** (si hay dos abiertos se sube al que sale primero; si solo está abierto el que sale después, se espera al
  que sale antes), y (b) la asignación a trenes usa la **hora de entrada al andén**: el pasajero toma el primer tren
  que sale después de que entra y tiene espacio (en la realidad el tren espera a que suba la gente del andén).
  Después de la corrección: 0 pasajeros sin tren y la carga del 19:40 coincide con la cuenta del plan (~1.200).
- La calibración se volvió a correr con el modelo corregido para que el CSV sea reproducible.

**Decisiones:**
- Se incluye la salida de 21:20 [A] y se simula hasta las 22:00 para que los que no caben en el de 20:35 tengan tren.
- Puertas: 6 en el tren a Rancagua y 8 en el Nos doble [S] (2 por lado y coche). Primera salida del Nos 17:03 [S].
- Tarifa efectiva Rancagua con las tarifas generales por tramo de la app: **$2.205** (antes $2.185 con tarifas
  estimadas). Adulto mayor de los tramos 1 y 2 sin dato: proporcional a la general [C].
- Valor del tiempo ~$3.000/h marcado [S], fuente a citar MDSF, Precios Sociales 2025, Tabla 2.1.

**Resultados:**
- Validación M/M/3 (λ = 1,5; μ = 0,6; s = 3): ρ, Wq, W, Lq, L y P(esperar) con error ≤ 1 % y todos dentro del IC 95 %.
- Calibración: f = 4,0 % deja el Lq de la boletería en la hora peak en 9,6 ± 1,8 (87 % de las réplicas entre 5 y 20).
  El valor inicial del plan (3 %, fórmula M/G/2) subestimaba porque la fila del peak no llega a régimen.
- Caso base (30 réplicas): la **boletería** es el cuello de botella de quien recarga (ρ peak 0,98, Wq 7,2 min, p95
  16 min, Lq peak 9,6); los torniquetes tienen holgura (ρ ≤ 0,35). El tren de **19:40** recibe ~1.205 pasajeros
  para una capacidad de 717 y deja ~488 abajo en el 100 % de las réplicas; el de 20:15 se llena. Tiempo total hasta
  la salida: 30,6 min si recarga, 20,5 si no, 3,0 en el Nos. Ningún tren Nos supera su capacidad.

**Archivos:** `src/parametros.py`, `src/modelo.py`, `src/simulacion.py`, `src/validacion_mm3.py`, `src/calibrar.py`,
`src/caso_base.py`, `resultados/*.csv`, `requirements.txt`, `PLAN.md`, `prompts/registro-prompts.md`.

---

## 4 · 2026-12-08 · Pruebas de carga, mejoras, economía, gráficos y README

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> Sigue con PLAN.md (v2.1). El caso base ya está validado. Ahora haz las pruebas de carga, las mejoras, la economía, los gráficos y el README.
> 1. Pruebas de carga: multiplica toda la demanda de ×0,8 a ×2,0 (pasos de 0,1, al menos 10 réplicas por punto). Para cada estación registra Wq, ρ peak y pasajeros por tren. Define y justifica un criterio de saturación (por ejemplo, ρ peak ≥ 0,95, Wq mayor que un umbral aceptable, o trenes sobre capacidad) e informa:
>
> * el límite máximo de demanda que soporta el sistema;
> * qué estación o tren falla primero.
>
> 2. Comparación con fórmulas: compara la boletería simulada con un M/M/2 calculado con λ promedio y con λ del peak, para mostrar por qué el modelo no se resuelve con las fórmulas del ramo.
> 3. Escenarios de mejora (30 réplicas cada uno, con la demanda actual y con demanda ×1,2):
>
> * E1: abrir las 4 boleterías en punta.
> * E2: fomentar el pago con tarjeta bancaria; baja la fracción que recarga (justifica cuánto) y considera que la validación es algo más lenta y que hay comisión bancaria.
> * E3: agregar una salida a Rancagua a las 19:20.
> * E4: E1 + E3.
> * E5: E2 + E3.
>
> Para cada uno: tabla antes/después de W, Wq, Lq, ρ, tiempo total hasta la salida del tren, pasajeros que quedan abajo por falta de capacidad y nuevo límite en la prueba de carga. Si aparece un nuevo cuello de botella al arreglar otro, indícalo.
> 4. Economía: con el itinerario del día completo y el plan:
>
> * margen diario del caso base y de cada escenario, con su costo incremental (boleteros extra, comisión bancaria, viaje adicional del tren de las 19:20 con su regreso o posicionamiento);
> * costo de la espera = horas-pasajero × valor del tiempo;
> * costo total = operación + espera;
> * sensibilidad del margen al costo por tren-km.
>
> Recomienda un escenario con números.
> 5. Gráficos en `resultados/` (PNG, colores UTEM: azul `#004EAA`, verde `#78BF26`, azul oscuro `#0B2341`, con etiquetas legibles para la presentación):
>
> * diagrama de la red de colas;
> * caso base por estación;
> * pasajeros por tren contra la capacidad;
> * prueba de carga;
> * comparación de escenarios;
> * economía.
>
> 6. Reproducibilidad: un solo comando que regenere todos los resultados, con semillas fijas, y que diga cuánto demora.
> 7. README.md completo: qué problema se modela, cómo instalar y ejecutar, estructura de archivos, el modelo y por qué no es M/M/s, la tabla de parámetros con su origen ([P], [A], [O], [S], [C]), la validación M/M/3, los resultados, las conclusiones, las limitaciones y las fuentes.
> Ejecuta todo, revisa que los gráficos se vean bien, corrige errores y muéstrame un resumen con los números principales y la recomendación. Registra este prompt en el registro y commitea sin hacer push.

**Qué hizo el agente:**
- `pruebas_carga.py`: demanda ×0,8–×2,0 (paso 0,1), 10 réplicas por punto, para Base y E1–E5 (78 configuraciones,
  780 réplicas). Guarda Wq, ρ, ρ peak y Lq peak por estación, % que queda abajo por servicio y pasajeros por tren.
- `comparacion_formulas.py`: boletería contra M/M/2 (λ promedio y λ peak), M/G/2 de Allen–Cunneen y M/M/2 por
  bloque de 30 min.
- `escenarios.py`: Base y E1–E5 con 30 réplicas a ×1,0 y ×1,2 (mismas semillas en todos: números aleatorios comunes).
- `economia.py`: ingresos, costos de operación (trenes, boleteros, otro personal, equipos, comisión), margen, costo
  de espera, costo total, Δ contra el caso base y sensibilidad del margen al costo por tren-km (punto de equilibrio).
- `graficos.py`: 8 PNG con colores UTEM y formato chileno (coma decimal): red de colas, caso base por estación,
  pasajeros por tren vs capacidad, prueba de carga, límites por escenario, fórmulas vs simulación, escenarios y
  economía. Se revisaron todos visualmente y se corrigieron.
- `ejecutar_todo.py`: comando único que regenera todo con semillas fijas y escribe `resultados/ejecucion.txt`.
- `simulacion.py`: réplicas en paralelo con un `ProcessPoolExecutor` reutilizable (11 procesos; `SIM_PROCESOS`
  para cambiarlo). Los resultados no dependen del número de procesos porque cada réplica fija su semilla.
- `parametros.py`: secciones 8 (economía) y 9 (escenarios) con origen de cada valor.
- `README.md` completo y `PLAN.md` v2.2 (secciones 5.1, 6, 7, 8.4, 10 y 12).

**Errores encontrados y corregidos:**
- **Choque de nombres en los CSV de trenes:** las filas se armaban como `{"escenario", "demanda": m, **tren}` y la
  columna `demanda` del tren (pasajeros) pisaba el multiplicador; `pruebas_carga.py` fallaba con `StopIteration`.
  Se renombró a `multiplicador` en `escenarios.py` y `pruebas_carga.py` y se volvieron a correr.
- **f-string con comillas dobles anidadas** (`f"{f["multiplicador"]}"`): válido solo desde Python 3.12; se cambió a
  comillas simples para que el código corra en versiones anteriores.
- **Gráficos:** en el 02 la leyenda tapaba la etiqueta de ρ = 0,95; en el 06 las barras con M/M/2 = ∞ no se
  distinguían (se rayaron); en el 08 los `$` de los montos se interpretaban como fórmulas LaTeX y borraban parte del
  título (se desactivó `text.parse_math`), y las etiquetas largas del eje se encimaban (se acortaron); en el 04 el
  eje logarítmico quedó con etiquetas en LaTeX crudo al desactivar las fórmulas (se formatearon a mano) y la leyenda
  tapaba una curva; en el 05 la leyenda decía "Trenes Rancaguaancagua" por un `replace` en cadena (se usó un
  diccionario de nombres).

**Decisiones:**
- **Criterio de saturación:** boletería Wq > 10 min o Lq peak > 20 (más que la fila observada); torniquetes
  Wq > 0,5 min o ρ peak ≥ 0,95; trenes ≥ 1 % de los pasajeros del servicio abajo. Límite = mayor m sin falla en ese
  punto ni en uno menor.
- **E2:** f baja de 4 % a 2 % (se supone que la mitad de quienes recargan lo hace con tarjeta y con la bancaria
  paga directo en el torniquete; el resto recarga en efectivo) y g sube de 10 % a 25 %; validación bancaria
  Triangular(2; 3; 7) s; comisión 1,5 % sobre esos viajes y campaña de $10 M prorrateada en 250 días hábiles.
- **E1:** las 4 boleterías ya existen; solo cuesta 2 boleteros media jornada (≈ $37 mil/día).
- **E3:** el tren de 19:20 cuesta 2 viajes de 82 km (ida y regreso/posicionamiento); no se le asigna demanda nueva
  (conservador).
- Rango de carga 0,8–2,0 en vez de 1,0–3,0 del plan v2: todo lo relevante ocurre antes de ×1,2.

**Resultados:**
- **Límite:** lo primero que falla es el **tren a Rancagua** (límite < ×0,8: el 19:40 deja gente abajo incluso con
  20 % menos demanda); la boletería llega a su límite en ×1,0 (Wq 13 min con ×1,1). Torniquetes y Tren Nos > ×2,0.
  Con E4 el límite sube a ×1,1.
- **Fórmulas:** M/M/2 con λ promedio da Wq 9,6 min, M/G/2 5,7 y con λ peak ρ = 1,18 → ∞; la simulación da 7,2 ± 1,5.
  La fila real va atrasada respecto de la demanda (transitorio): no se resuelve con fórmulas estacionarias.
- **Escenarios (×1,0):** tiempo total medio Rancagua Base 21,0 → E1 20,7 · E2 20,3 · E3 12,0 · **E4 11,6** ·
  E5 11,6 min; pasajeros que quedan abajo 1.001 → 9 (E3) / 5 (E4). Wq boletería 7,2 → 0,13 (E1) / 0,31 (E2).
  Nuevo cuello con ×1,2: trenes de 18:00, 19:20 y 20:15 sobre 717.
- **Economía (×1,0, M$/día):** ingresos 66,15; margen base 21,1 (31,9 %); Δ costo total E1 −0,03 · E2 +0,02 ·
  E3 −0,56 · **E4 −0,59** · E5 −0,45 (con ×1,2: E4 −2,31). Equilibrio del costo por tren-km: $13.600 (base),
  $13.100 (E4).
- **Recomendación: E4** (4 boleterías en punta + salida 19:20).

**Archivos:** `src/parametros.py`, `src/simulacion.py`, `src/escenarios.py`, `src/pruebas_carga.py`,
`src/comparacion_formulas.py`, `src/economia.py`, `src/graficos.py`, `src/ejecutar_todo.py`, `resultados/*.csv`,
`resultados/*.png`, `resultados/ejecucion.txt`, `README.md`, `PLAN.md`, `requirements.txt`,
`prompts/registro-prompts.md`.

---

## 5 · 2026-12-08 · Ajustes finales: límite del tren, escenario E6 e idioma

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> Ajustes finales. Todo en español.
>
> 1. Límite del tren: extiende la prueba de carga hacia abajo (×0,5 a ×0,8) para encontrar con qué demanda el itinerario actual a Rancagua deja de dejar pasajeros abajo. Informa ese límite en pax/min y como porcentaje de la demanda actual. Haz lo mismo para E3 y E4.
> 2. Escenario E6 = E4 + más capacidad en el peak: evalúa con demanda ×1,2 qué hace falta para que ningún tren quede sobre capacidad. Por ejemplo, unidad doble (2 × 717) en las salidas de 18:00, 19:20 y 20:15, o una salida adicional. Incluye su costo en la economía y compáralo con E4.
> 3. Idioma: revisa que README.md, prompts/registro-prompts.md, PLAN.md, los gráficos y los CSV estén completamente en español, y corrige lo que haya quedado en inglés.
> 4. Vuelve a correr `ejecutar_todo.py`, actualiza el README con los nuevos números y la recomendación final, registra el prompt y commitea sin push.
>
> Muéstrame el resumen final en español.

**Qué hizo el agente:**
- `pruebas_carga.py`: grilla extendida a ×0,5–×2,0 (16 puntos × 8 escenarios × 10 réplicas = 1.280 réplicas).
  Nueva tabla `carga_limite_trenes.csv`: límite del tren a Rancagua interpolado donde el % que queda abajo cruza
  el 1 %, expresado como múltiplo, % de la demanda actual, λ media y λ peak en pax/min, y el mayor m con cero
  pasajeros abajo. Se calcula para Base, E3, E4, E6a y E6b.
- `modelo.py`: cada tren a Rancagua lleva su propia capacidad y cantidad de puertas; `schedule_andenes` usa las
  puertas del tren que está abierto. Permite trenes con unidad doble (1.434 pax, 12 puertas) sin cambiar los sorteos
  de los demás trenes (números aleatorios comunes).
- `escenarios.py`: los escenarios pasan a una tabla `CAMBIOS` (boleterías, bancaria, salidas extra, dobles) y se
  agregan **E6a** (E4 + unidad doble en 18:00, 19:20 y 20:15) y **E6b** (E4 + salidas 17:45, 19:10 y 20:00). El
  resumen cuenta los trenes con demanda media sobre la capacidad y cuáles son.
- Antes de fijar E6 se probaron cinco variantes sobre E4 con ×1,2 y 30 réplicas (programa auxiliar fuera del
  repositorio): dobles en 19:20 y 20:15 (no alcanza: el 18:00 queda sobre 717 en el 93 % de las réplicas), dobles en
  18:00, 19:20 y 20:15, dobles en 18:00 y 19:20 + salida 20:00, tres salidas extra, y cuatro dobles.
- `economia.py`: el costo de trenes se calcula desde la tabla de cambios: cada salida extra suma 2 viajes y cada
  salida doble suma 2 viajes de la unidad acoplada al 80 % del costo por tren-km [S].
- `parametros.py`: `DOBLES_E6A`, `SALIDAS_EXTRA_E6B`, `FACTOR_UNIDAD_ACOPLADA = 0,8`, `VIAJES_POR_SALIDA = 2`,
  con su justificación.
- `graficos.py`: E6a/E6b en los gráficos 05, 07 y 08; sensibilidad con Base, E4, E6a y E6b.
- Idioma: los CSV escriben `sí`/`no` en vez de `True`/`False`, `infinito` en vez de `inf` y vacío en vez de `nan`;
  las columnas `pct_…` pasan a `porc_…` (`R_porc_abajo`, `margen_porc`, `ocupacion_porc`, etc.); en el registro
  "script de borrador" pasa a "programa auxiliar de borrador". Se mantuvieron los términos técnicos que se usan
  así en el ramo y en Chile: "peak" (hora peak), "p95", "ic95", "pax", y los nombres de funciones y clases de CIW
  (`Schedule`, `PoissonIntervals`). Los prompts textuales del usuario no se modificaron.
- README (secciones 7.3–9), PLAN.md v2.3 y este registro; `ejecutar_todo.py` corrido de nuevo (8,6 min).

**Errores encontrados y corregidos:**
- El programa auxiliar de exploración de E6 falló en Windows porque `ProcessPoolExecutor` vuelve a importar el
  programa principal en cada proceso; se agregó el bloque `if __name__ == "__main__":`.
- Al editar con un programa auxiliar, dos textos con la secuencia de escape de salto de línea quedaron con un salto
  de línea real dentro de una cadena
  (`graficos.py` y `pruebas_carga.py`, error de sintaxis). Se detectó revisando la sintaxis de todos los módulos
  antes de correr y se corrigió.
- Gráficos: en el 05 la etiqueta "demanda ×1,2" quedaba encima de la barra de E6b (se movió a la izquierda); en
  el 04 la leyenda del panel de utilización tapaba la curva de la boletería al extender la grilla a ×0,5 (se movió
  arriba, en una fila).

**Decisiones:**
- El límite del tren se interpola entre puntos de la grilla porque el paso de 0,1 es grueso para dar pax/min.
- E6 se presenta en dos variantes porque el usuario propuso ambas (unidad doble o salida adicional) y tienen el
  mismo costo total con ×1,2 pero distinto efecto: E6b baja el tiempo a 8,3 min, E6a cuesta menos de operar y no
  requiere surcos nuevos. Se recomienda E6a como paso de crecimiento y E6b si hay capacidad de vía.
- La unidad acoplada se cobra al 80 % del tren-km (no requiere otro maquinista) [S]; no se cobra material rodante
  nuevo (se supone reserva disponible) [S].

**Resultados:**
- **Límite del itinerario actual a Rancagua:** ×0,62 = **15,5 pax/min de media (20,0 en el peak), 62 % de la
  demanda actual**; cero pasajeros abajo solo con ×0,5. E3: ×1,09 (27,3 pax/min, 109 %). E4: ×1,10 (27,5 pax/min,
  110 %). E6a: ×1,39 (34,8). E6b: ×1,38 (34,6).
- **E6 con ×1,2:** 0 pasajeros abajo y ningún tren sobre capacidad en las 30 réplicas (E4 deja ≈ 270 abajo).
  Tiempo total medio Rancagua: E4 12,7 · E6a 11,6 · E6b 8,3 min.
- **Economía con ×1,2 (M$/día):** costo total E4 49,99 · E6a 53,25 · E6b 53,24. E6 cuesta ≈ $3,25 M/día más que E4
  (≈ $12.000 por pasajero que deja de quedar abajo); margen E4 41,3 % · E6a 36,9 % · E6b 35,8 %.
- **Recomendación final:** E4 hoy (menor costo total con ×1,0 y ×1,2); cuando la demanda pase de ×1,1, agregar
  capacidad con E6a (o E6b si hay surcos y maquinistas) como decisión de nivel de servicio.

**Archivos:** `src/modelo.py`, `src/parametros.py`, `src/simulacion.py`, `src/escenarios.py`,
`src/pruebas_carga.py`, `src/economia.py`, `src/graficos.py`, `resultados/*.csv`, `resultados/*.png`,
`resultados/ejecucion.txt`, `README.md`, `PLAN.md`, `prompts/registro-prompts.md`.

---

## 6 · 2026-12-09 · Sensibilidad de los supuestos [S]

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> Sigue con PLAN.md. Ahora quiero comprobar que las conclusiones no dependen de los supuestos marcados como [S].
>
> 1. Haz un análisis de sensibilidad (30 réplicas por punto, demanda actual y ×1,2, caso base y E4) moviendo un supuesto a la vez:
>    * fracción con tarjeta bancaria *g*: 5 %, 10 %, 20 %;
>    * tiempos de validación en torniquete: −50 % y +50 %;
>    * torniquetes del Nos: 4, 6 y 8;
>    * puertas por tren: 4 y 8 en Rancagua;
>    * perfil de demanda: un peak más plano y uno más marcado que el actual, con la misma demanda total;
>    * fracción que recarga *f*: 3 % y 5 %;
>    * valor del tiempo: $2.000 y $5.000/h (solo en la economía).
> 2. Para cada uno informa si cambia: el cuello de botella principal, el límite de carga del tren a Rancagua, el ranking de escenarios por costo total y la recomendación (E4 hoy, E6a con ×1,2).
> 3. Guarda las tablas en `resultados/`, agrega un gráfico tipo tornado con colores UTEM y súmalo a `ejecutar_todo.py`.
> 4. Agrega una sección de sensibilidad al README y a PLAN.md, y anota en cada supuesto [S] de `parametros.py` hasta dónde se puede mover sin que cambie la recomendación.
>
> Ejecuta todo, corrige errores y muéstrame un resumen: qué supuestos importan y cuáles no. Registra este prompt en el registro y commitea sin hacer push.

**Qué hizo el agente:**
- `modelo.py`: la configuración del escenario puede traer `factor_validacion` (escala los tres tiempos de validación)
  y `puertas_rancagua`; sin esas claves usa los valores de `parametros.py` tal cual.
- `parametros.py`: `tasas_por_bloque` acepta otros pesos por bloque (misma demanda total, distinto peak).
- `economia.py`: `costos_operacion` acepta la fracción bancaria (la comisión cambia con *g*).
- Se comprobó que estos cambios no alteran nada: con los valores actuales, `caso_base.py`, `escenarios.py` y
  `economia.py` reprodujeron los CSV commiteados sin una sola diferencia.
- `sensibilidad.py` (nuevo): 15 variantes (referencia + 2 niveles de cada supuesto). Para cada una simula Base, E3,
  E4, E5, E6a y E6b con ×1,0 y ×1,2 (30 réplicas) y el límite del tren de Base (m = 0,4–0,9) y de E4 (m = 0,8–1,5)
  con 10 réplicas por punto. Informa el cuello de botella (índice = indicador / umbral de `pruebas_carga.py`), el
  límite interpolado, el ranking por costo total, la recomendación con la regla del README y si cada uno cambia.
  Escribe `sensibilidad_resumen.csv`, `_detalle.csv`, `_limite.csv` y `_valor_tiempo.csv`.
- `graficos.py`: `09_sensibilidad.png`, tornado del límite del tren y del ahorro de E4 frente a hoy. Si todavía no
  existe el CSV, se omite sin error.
- `ejecutar_todo.py`: la sensibilidad es un paso opcional (`SIM_SENSIBILIDAD=1`).
- **Umbral del valor del tiempo** (sin re-simular, sobre `escenarios_resumen.csv`, porque el costo total es lineal en
  el valor del tiempo): con ×1,0 gana la base hasta $1.720/h, E1 hasta $2.170/h, **E4 entre $2.170 y $17.790/h** y
  E6b desde ahí; con ×1,2, E4 entre $1.220 y $11.270/h. Anotado en README 7.6, PLAN.md 8.5 y `parametros.py`.
- README (7.6, estructura y limitaciones), PLAN.md (8.5, 8.6 y paso 6c), `prompts/plan-prompts.md`.

**Errores y problemas:**
- La simulación completa (≈ 4.000 réplicas en 11 procesos) se lanzó tres veces y no terminó: el computador se apagó
  por la exigencia sostenida de CPU. Por indicación del usuario no se volvió a ejecutar; se deja el código listo y
  documentado, y los resultados de colas quedan pendientes.

**Decisiones:**
- Se simulan 6 escenarios y no solo Base y E4 porque el ranking y la regla de recomendación (E6a con ×1,2) los
  necesitan. E1 y E2 quedan fuera de la re-simulación porque no tocan el itinerario.
- Con la campaña bancaria (E2, E5) la meta de 25 % no se mueve con *g*, y *f* baja a la mitad, igual que hoy.
- Se informa que el límite "cambia" si se mueve más de 0,05 veces la demanda (media celda de la grilla).
- La sensibilidad no corre por defecto para no exigir el equipo; con `SIM_PROCESOS=4` da los mismos números con
  menos carga.

**Archivos:** `src/sensibilidad.py`, `src/modelo.py`, `src/parametros.py`, `src/economia.py`, `src/graficos.py`,
`src/ejecutar_todo.py`, `README.md`, `PLAN.md`, `prompts/registro-prompts.md`, `prompts/plan-prompts.md`.

---

## 7 · 2026-12-09 · Ejecución de la sensibilidad

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> El análisis de sensibilidad del prompt #6 quedó programado (`src/sensibilidad.py`, gráfico `09_sensibilidad.png` en `graficos.py`, paso opcional en `ejecutar_todo.py`), pero no se ejecutó: los resultados de colas están pendientes. Ahora ejecútalo completo.
>
> 1. Corre `src/sensibilidad.py` con los niveles y réplicas ya definidos y genera los CSV `sensibilidad_resumen.csv`, `_detalle.csv`, `_limite.csv` y `_valor_tiempo.csv`, y el gráfico `09_sensibilidad.png`. Si aparece algún error, corrígelo y dime qué era.
> 2. Revisa el gráfico tornado y corrige lo que no se lea bien.
> 3. Con los resultados reales, completa:
>    * la sección de sensibilidad del README (7.6) y de PLAN.md (8.5–8.6);
>    * en `parametros.py`, hasta dónde se puede mover cada supuesto [S] sin que cambie la recomendación;
>    * lo que figure como pendiente en esas secciones y en las limitaciones.
> 4. Para cada supuesto, dime si cambia: el cuello de botella principal, el límite de carga del tren a Rancagua, el ranking de escenarios por costo total y la recomendación (E4 hoy, E6a con ×1,2). Cierra con cuáles supuestos importan y cuáles no.
>
> Registra este prompt como entrada nueva (#7, ejecución de la sensibilidad) en `prompts/registro-prompts.md`, actualiza `prompts/plan-prompts.md` (marca la sensibilidad como hecha y corre la numeración de los prompts que siguen) y commitea sin push. Muéstrame el resumen en español.

**Qué hizo el agente:**
- `sensibilidad.py`: antes de correr se agregó un **punto de control por variante**. Cada variante guarda sus
  resultados en `.control_sensibilidad/` apenas termina, así que si el equipo se apaga, la corrida sigue desde
  donde quedó. La carpeta se borra al terminar bien y está en `.gitignore`. Se probó con 2 réplicas: la segunda
  pasada lee el punto de control y da el mismo ranking.
- Corrida completa con `SIM_PROCESOS=6`: 13 variantes simuladas, ≈ 6.500 réplicas, **1.497 s (25 min)**, sin
  errores. Cada variante demoró 102–122 s. Se generaron los 4 CSV de `resultados/sensibilidad_*`.
- `graficos.py`, `09_sensibilidad.png` rehecho después de revisarlo:
  - se agregó un tercer panel con el límite del tren con E4, que es donde se ven *g* y el perfil;
  - cada supuesto tiene dos barras finas (nivel bajo arriba, nivel alto abajo), así las etiquetas no se tapan;
  - se dice "sin cambio" cuando el supuesto no mueve el indicador;
  - el nivel "4" ya no aparece como "4.0";
  - el valor actual pasó al eje x;
  - las notas ya no tapan el título, el eje ni las líneas.
- Análisis de cada supuesto (README 7.6):
  - **Cuello de botella principal:** no cambia con ningún supuesto (siempre el tren a Rancagua).
  - **Límite del tren:** solo lo mueve el perfil de demanda: hoy 0,52–0,67 en vez de 0,62, y con E4 0,87–0,98 en
    vez de 1,10. Con otro perfil, E4 deja abajo 1,6–3,3 % ya con la demanda actual.
  - **Ranking:** el primer lugar cambia solo con *f* = 3 % (gana E3) y con $2.000/h (gana la base). El resto son
    intercambios entre E3 y E5 o entre E6a y E6b, separados por menos de $0,15 M/día.
  - **Recomendación:** E6a con ×1,2 no cambia con ningún supuesto. E4 hoy cambia a E3 si *f* < ≈ 3,4 %, y a la
    base si el valor del tiempo es < $2.170/h.
  - **Importan:** perfil de demanda, *f* y valor del tiempo. **No importan:** validación, torniquetes del Nos,
    puertas y *g*.
- README: 7.6 con la tabla completa y la conclusión, punto 6 de las conclusiones, limitaciones (se quitó el
  "pendiente") y tiempo de ejecución. PLAN.md: 8.5 (confirmación simulada del valor del tiempo), 8.6 con
  resultados y el paso 6c marcado como hecho. `parametros.py`: rango sin cambio de recomendación junto a cada
  supuesto [S] movido. `ejecutar_todo.py`: réplicas y tiempo reales de la sensibilidad.

**Errores y problemas:**
- La simulación no falló. El problema del prompt #6 (el equipo se apagó por la carga de CPU) se resolvió corriendo
  con 6 procesos en vez de 11 y con el punto de control. Los números no dependen de la cantidad de procesos.
- El primer tornado no se leía bien:
  - etiquetas encimadas cuando los dos niveles daban el mismo valor;
  - "4.0" y "8.0" en vez de 4 y 8, porque `leer()` convierte el texto en número;
  - "actual 0,62" sobre el título;
  - "no cambia" y la nota roja sobre el eje x.

**Decisiones:**
- No se modificó la regla de `cambia_ranking` (cualquier cambio de orden) para no re-simular. En el README se
  explica qué cambios son de primer lugar y cuáles son empates prácticos.
- El umbral del valor del tiempo del README se mantiene en $2.170/h: incluye E1, que gana entre $1.720 y $2.170/h.
  `sensibilidad_valor_tiempo.csv` da $2.160/h porque no incluye E1 ni E2.
- Con *f* = 3 % gana E3 por solo $0,02 M/día. Se presenta como "la salida de 19:20 se mantiene; lo que depende de
  *f* son los boleteros extra", no como un cambio de fondo.

**Archivos:** `src/sensibilidad.py`, `src/graficos.py`, `src/parametros.py`, `src/ejecutar_todo.py`, `.gitignore`,
`resultados/sensibilidad_resumen.csv`, `resultados/sensibilidad_detalle.csv`, `resultados/sensibilidad_limite.csv`,
`resultados/sensibilidad_valor_tiempo.csv`, `resultados/09_sensibilidad.png`, `README.md`, `PLAN.md`,
`prompts/registro-prompts.md`, `prompts/plan-prompts.md`.

---

## 8 · 2026-12-09 · Repositorio limpio y trazabilidad

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> Deja el repositorio listo para entregar. El análisis de sensibilidad ya está hecho (registro #7).
>
> 1. Archivos que sobran: revisa qué archivos no se usan (por ejemplo `src/prototipo_validacion.py`, `TRASPASO.md` y los `.gitkeep`). Bórralos o muévelos a una carpeta `docs/historial/`, según convenga para la trazabilidad, y explica cada decisión.
> 2. README: revisa que la estructura de carpetas, los comandos, los tiempos de ejecución (incluida la sensibilidad) y las versiones probadas de Python coincidan con el repositorio real, y que cada tabla coincida con los CSV de `resultados/`.
> 3. Registro de prompts: revisa que el encabezado y cada entrada (#1 a #8) tengan prompt, qué hizo el agente, archivos, errores y decisiones, y que la numeración coincida con `prompts/plan-prompts.md`.
> 4. Tabla de cumplimiento: agrega al README una tabla corta "requisito del enunciado → dónde se cumple" (archivo, sección o gráfico), que cubra cada criterio de la rúbrica.
> 5. Reproducibilidad: corre `ejecutar_todo.py` (sin la sensibilidad) desde un clon limpio y confirma que los resultados son idénticos.
>
> Registra este prompt como #8, márcalo como hecho en `prompts/plan-prompts.md` y commitea sin push. Muéstrame el resumen en español.

**Qué hizo el agente:**
1. **Archivos que sobran** (con `git mv`, que conserva la historia de cada archivo):
   - `src/prototipo_validacion.py` → `docs/historial/`. Es el prototipo de la v1 y ningún paso lo importa. No se
     borró porque el registro #1 lo cita. Se comprobó que sigue corriendo desde la nueva ubicación y da los
     números del registro #1.
   - `TRASPASO.md` → `docs/historial/`. Era el traspaso entre integrantes antes del rediseño v2 y el prompt #2 lo
     cita. Se actualizó su ruta en `CLAUDE.md`.
   - `docs/historial/README.md` (nuevo): qué es cada archivo y dónde se cita.
   - `resultados/.gitkeep` se borró, porque la carpeta ya tiene 31 archivos.
   - `presentacion/.gitkeep` se dejó, porque la carpeta sigue vacía hasta el prompt de la presentación y sin el
     archivo git no la guarda. Se borra cuando llegue la presentación.
2. **README contra el repositorio y los CSV:** se generaron desde los CSV los mismos valores que muestra cada tabla
   (secciones 6, 7.1–7.6) y se compararon uno por uno.
   - Se corrigieron tres diferencias:
     - p95 de la base con ×1,2: 62,3 → 62,2 (el CSV dice 62,25).
     - Trenes sobre capacidad de E5 con ×1,2: 3 → 4 (el de 19:40 también pasa de 717 en el 10 % de las réplicas).
     - Cargas de los "cuellos de botella nuevos": 742/775/853 → 743/780/852. Ahora son las de E4, igual que en el
       párrafo anterior.
   - Instalación: versiones probadas (3.15.2 y 3.12.10) y una tabla de tiempos, con ≈ 2.100 réplicas en ≈ 9 min
     para el comando único y ≈ 6.500 en ≈ 25 min para la sensibilidad. Se agregaron `SIM_PROCESOS`,
     `SIM_SENSIBILIDAD` y el punto de control.
   - Estructura de carpetas rehecha: `CLAUDE.md`, `plan-prompts.md`, `docs/historial/`, `presentacion/`, grupos de
     CSV, 9 gráficos y versiones exactas.
   - La pregunta del problema ahora incluye la capacidad adicional (E6).
   - `PLAN.md` §5.1, §10 y §12 quedaron al día.
3. **Registro:**
   - El encabezado ahora dice qué agente y modelo se usó en cada etapa (Opus 5.5 desde el #2, según la firma de
     los commits) y cómo se trabaja.
   - La entrada #1 no tenía "Decisiones" y la #2 no tenía "Errores": se completaron con lo que ya decía cada una.
   - La numeración coincide con `plan-prompts.md` (6–8 hechos; quedan 9–11).
4. **Tabla de cumplimiento** al inicio del README: 18 filas que cubren los 5 criterios de la rúbrica y cada
   requisito del enunciado, con la sección, el archivo y el gráfico. La presentación (criterio 5) queda marcada como
   pendiente.
5. **Reproducibilidad:**
   - Se hizo un clon limpio de `7dcd613` con un entorno nuevo (`python -m venv` + `pip install -r requirements.txt`;
     Python 3.15.2, CIW 3.2.7, numpy 2.5.5, matplotlib 3.11.2).
   - `ejecutar_todo.py` con `SIM_PROCESOS=6` terminó sin errores en 9,7 min.
   - **30 de 31 archivos de `resultados/` salieron idénticos byte a byte.** Solo cambia `ejecucion.txt`, que
     registra la fecha y los procesos, y se dejó el commiteado.

**Errores y problemas:**
- Al revisar el README se encontraron las tres diferencias con los CSV que se describen arriba.
- El primer borrador de la tabla de tiempos decía ≈ 3.300 réplicas. Al contarlas por paso
  (calibración 210 + base 30 + fórmulas 30 + escenarios 480 + carga 1.280 + M/M/3 10) dan ≈ 2.100.
- El primer borrador del encabezado decía "Opus 5.5 desde el #6". La firma de los commits muestra que se usa desde
  el #2.
- Python 3.12 ya no está instalado en el equipo (`py -0` solo muestra 3.15), así que el clon limpio se probó con
  3.15.2. La prueba con 3.12.10 del 8-dic (`019ff3a`) sigue valiendo, porque desde entonces no cambió nada que
  afecte esos CSV.

**Decisiones:**
- Mover en vez de borrar lo que el registro cita, para que cada referencia del registro siga llevando a un
  archivo.
- Las entradas antiguas del registro no se reescriben. Solo se completan las secciones que faltaban y se anota la
  nueva ubicación de los archivos.
- La tabla de cumplimiento va antes de la sección 1, para que el profesor la vea primero, y no cambia la numeración
  de las secciones.
- No se volvió a correr la sensibilidad en el clon (el prompt pedía hacerlo sin ella). Sus CSV y
  `09_sensibilidad.png` vienen del commit `7dcd613`, y el gráfico se regeneró idéntico en el clon.

**Archivos:** `docs/historial/README.md` (nuevo), `docs/historial/TRASPASO.md` y
`docs/historial/prototipo_validacion.py` (movidos), `resultados/.gitkeep` (borrado), `CLAUDE.md`, `README.md`,
`PLAN.md`, `prompts/registro-prompts.md`, `prompts/plan-prompts.md`.

---

## 9 · 2026-12-10 · Presentación UTEM y guion de defensa

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> Ahora la presentación. El código y los resultados ya están cerrados.
>
> 1. Arma la presentación siguiendo la sección 11 de PLAN.md (~15 láminas), con el Manual de Identidad Visual de UTEM (https://www.utem.cl/universidad/presentacion/identidad/, es el enlace del enunciado): colores, tipografía y uso del logo. Debe cubrir los 4 puntos que exige el enunciado: el problema, las decisiones de diseño, la evidencia de cumplimiento de cada requisito (y de los objetivos de aprendizaje: parámetros λ, μ, T, s, uso de CIW, indicadores W, L, Wq, Lq, ρ, mejoras) y la justificación de supuestos y cálculos, incluida la sensibilidad (README 7.6).
> 2. Usa los gráficos de `resultados/` y los números del README. Ninguna cifra puede salir de otro lado.
> 3. Somos 2 integrantes: Renato Moyano y Sebastián Ramírez. Reparte las láminas en forma equilibrada (los dos tienen que exponer partes técnicas, no solo uno la introducción) e indica quién presenta cada una.
> 4. Escribe un guion de defensa en `presentacion/`: las preguntas probables (las de PLAN.md sección 11, las de la sensibilidad y otras que se te ocurran) con una respuesta corta y el dato que la respalda, repartidas entre los dos.
> 5. Guarda la presentación en `presentacion/` como PowerPoint (.pptx), con notas del orador en cada lámina.
>
> Registra este prompt y commitea sin hacer push.

**Qué hizo el agente:**
- **Manual UTEM.** Descargó el Manual de Identidad Visual 2026 desde el enlace del enunciado
  (`MANUAL_UTEM_2026.pdf`, 44 páginas). Como el texto del PDF no se puede extraer (fuentes convertidas en curvas),
  renderizó las páginas y las leyó como imagen. De ahí salen:
  - los colores institucionales: azul #004EAA (Pantone 2145) y verde #78BF26 (Pantone 368), más el blanco
    (cap. 4.1), y el complementario azul oscuro #0B2341 (Pantone 289, cap. 4.4);
  - la tipografía: Calibri, una de las dos fuentes que el manual indica para uso ofimático (cap. 5.3 y cuadro 5.5);
  - el uso del logo: en colores institucionales sobre fondo blanco y, sobre fondo saturado, con la heráldica en
    blanco (cap. 4.6, fig. 6).
- **Logo.** Extrajo los dos logos como vectores de las páginas 11 y 29 del manual (sin redibujarlos ni
  deformarlos). Cambió los colores CMYK convertidos (#004C9C, #7AB82E) por los HEX oficiales, quitó el fondo azul
  oscuro de la versión para fondos saturados y los rasterizó a PNG con transparencia
  (`presentacion/fuente/logos/`).
- **Generador.** `presentacion/fuente/generar_presentacion.js` (pptxgenjs) arma el archivo con:
  - dos diseños: contenido sobre fondo blanco, y portada y cierre sobre el azul oscuro complementario;
  - secciones, el tema UTEM y notas del orador en cada lámina.
  Las cifras salen del README y de los CSV de `resultados/`, y los gráficos son los PNG de `src/graficos.py`. Hay
  dos gráficos nativos de PowerPoint con datos del repositorio: λ por bloque (`parametros.py`) y la calibración de
  *f* (`calibracion_fraccion_boleteria.csv`).
- **Presentación.** `presentacion/Trabajo2_EFE_Alameda.pptx`, 18 láminas:
  - **Renato (9):** portada, problema, red de colas, decisiones de diseño, por qué no es M/M/s, caso base (W, L,
    Wq, Lq, ρ), tren de 19:40, economía y evidencia de cumplimiento.
  - **Sebastián (9):** origen de los datos, λ, μ, T y s, CIW y validación M/M/3, calibración de *f*, pruebas de
    carga, mejoras, antes/después, sensibilidad y conclusiones.
  - Cada lámina indica quién expone. Las notas suman ≈ 26 min (12,5 y 13,5).
- **Guion.** `presentacion/guion-defensa.md`: el reparto de láminas, qué láminas saltar si el tiempo es menor y
  29 preguntas probables. Cada una tiene responsable, una respuesta corta y el dato con su lámina.
- **Revisión.**
  - `validate.py` del archivo: aprobado.
  - Se exportó cada lámina a imagen con PowerPoint y se revisaron todas, dos veces.
  - Se comprobó que las 18 láminas tienen notas y que no queda texto de relleno.
- README (tabla de cumplimiento y estructura), PLAN.md (paso 7), `prompts/plan-prompts.md` (prompt 10) y `.gitignore`
  (`node_modules/`).

**Errores encontrados y corregidos:**
- Primera revisión visual:
  - los títulos quedaban centrados (los placeholders de título centran por defecto);
  - varias cifras se separaban de su unidad al cortar la línea ("IC 95 / %", "(g / = 10 %)", "15,5 / pax/min").
    Se agregó un paso que pone espacios no separables entre cada cifra y su unidad;
  - el eje del gráfico de λ partía en −5 con pasos irregulares;
  - las líneas de código de la lámina 8 se cortaban;
  - en la lámina 16 las tarjetas tapaban el logo, y en la 18 el número de lámina quedaba sobre el logo.
- En la tabla antes/después se mezclaban límites interpolados (1,09; 1,39) con límites de la grilla (0,6). Se dejó
  la fila del README, toda en la grilla de 0,1. Los interpolados se usan solo en las láminas 12 y 18, donde se
  presentan como tales.
- La lectura automática del manual (por web) no pudo leer el PDF. Por eso se leyó localmente como imagen, como se
  describe arriba.

**Decisiones:**
- **18 láminas en vez de ~15.** Así cada uno expone 9 y la evidencia de cumplimiento tiene su propia lámina. El
  guion indica qué láminas saltar si el tiempo es menor.
- **Calibri y no Aptos.** El manual permite las dos para uso ofimático. Calibri se ve igual en cualquier versión de
  Office.
- **Colores HEX exactos en cada forma.** Además se escribe el tema UTEM en el archivo, así el archivo se ve bien
  aunque se regenere sin el paso que aplica el tema.
- **Validación con W, L y Lq.** El README solo trae Wq y Lq por estación, pero el enunciado pide W y L. Se tomaron
  de `base_estaciones.csv` y se agregó el control con la ley de Little (L = λ·W ≈ 9,0 en la boletería).

**Archivos:** `presentacion/Trabajo2_EFE_Alameda.pptx`, `presentacion/guion-defensa.md`,
`presentacion/fuente/generar_presentacion.js`, `presentacion/fuente/package.json`,
`presentacion/fuente/package-lock.json`, `presentacion/fuente/logos/*`, `README.md`, `PLAN.md`,
`prompts/registro-prompts.md`, `prompts/plan-prompts.md`, `.gitignore`.

---

## 10 · 2026-12-10 · Revisión final contra la rúbrica y entrega

**Modelo:** Claude Opus 5.5 · esfuerzo medio

**Prompt:**
> Revisión final antes de entregar. Revisa el repositorio y la presentación contra `enunciado/rubrica-trabajo-2.pdf`, criterio por criterio, y dime qué nivel alcanzaría cada uno (excelente, bueno, suficiente) y por qué. Corrige lo que se pueda arreglar sin rehacer la simulación. Confirma que el repositorio es accesible para el profesor y que el README tiene el enlace a la presentación. Registra este prompt, commitea y haz push.

**Qué hizo el agente:**
- **Acceso al repositorio.** Con `gh repo view` el repositorio aparece como **privado**, y sin sesión la API de
  GitHub y los archivos responden 403/404. El profesor no puede verlo todavía. Cambiar la visibilidad o invitar
  colaboradores es una configuración de la cuenta `FiruKitsune`, así que el agente no la cambió y la dejó como
  pendiente del grupo.
- **Presentación editada a mano.** El `.pptx` tenía cambios hechos por el grupo en PowerPoint después del commit del
  prompt #9:
  - se borró la lámina 17 (evidencia de cumplimiento);
  - los encabezados W y L de las láminas 8 y 10 pasaron a Ww y Lw;
  - el título de la portada pasó a "Colas en Estación Alameda EFE";
  - se quitó "¿Preguntas?" de la lámina de cierre.

  Se le preguntó al usuario por cada cambio y decidió mantener los tres primeros. Con eso:
  - se corrigió en el `.pptx` la nota del orador de la portada, que aún nombraba la lámina borrada;
  - se llevó todo al generador, que ahora produce el mismo texto y las mismas notas que el archivo editado
    (comprobado regenerando en una ruta aparte y comparando);
  - se agregó `SALIDA_PPTX` al generador para poder regenerar sin sobrescribir la presentación.
- **Guion** (`presentacion/guion-defensa.md`), rehecho para 17 láminas:
  - Renato 8 láminas (≈ 11,5 min) y Sebastián 9 (≈ 13,5 min);
  - las preguntas de la lámina borrada pasaron a la de conclusiones;
  - se agregó una nota que explica la notación Ww y Lw.
- **README:**
  - integrantes y enlaces a la presentación, al guion y al registro al inicio;
  - la fila de la presentación de la tabla de cumplimiento, con 17 láminas y su contenido;
  - en 7.5, la sensibilidad a la tarifa efectiva: el margen se anula con $1.501 hoy y $1.551 con E4, o sea, con
    30–32 % menos de tarifa o con ≈ 20.400–21.100 pasajeros al día. Es una cuenta con los costos ya calculados,
    sin re-simular.
- PLAN.md (pasos 7 y 9), `prompts/plan-prompts.md` (prompts 10 y 11) y este registro.

**Evaluación por criterio** (con la rúbrica `enunciado/rubrica-trabajo-2.pdf`):

| Criterio | Nivel esperado | Por qué |
|---|---|---|
| 1. Modelado y diseño (20) | **Excelente** | Proceso real y acotado, con datos públicos, de la app EFE y observados. Tiene 3 colas en serie (boletería → torniquetes → andén) y colas con s = 10, 6 y 6–8 puertas. Se demostró que no se resuelve con fórmulas (M/M/2 da ∞ en el peak). El modelo económico está completo: ingresos, sueldos, operación, margen de 31,9 %, y sensibilidad al tren-km, al valor del tiempo y a la tarifa. Riesgo menor: los costos son supuestos [S], aunque todos sensibilizados. |
| 2. Parámetros y simulación (20) | **Excelente** | λ, μ, T y s justificados con su origen. *f* calibrada contra lo observado. Validación M/M/3 contra Erlang C (error ≤ 1 %). W, L, Wq, Lq y ρ interpretados con IC 95 % y ley de Little. Pruebas de carga con criterio de saturación y límites en pax/min. Sensibilidad de 7 supuestos. Riesgo menor: la notación Ww/Lw de las láminas 8 y 10 puede generar una pregunta (el guion la explica). |
| 3. Mejoras y re-simulación (20) | **Excelente** | Cuello de botella preciso (el hueco 19:00–19:40 y el tren de 19:40). Siete escenarios operativos con su costo, re-simulados con ×1,0 y ×1,2. Comparación antes/después, nuevos cuellos de botella identificados y recomendación accionable (E4 hoy, E6a al crecer la demanda). |
| 4. Entregables y prompts (10) | **Excelente cuando el profesor tenga acceso; hoy, en riesgo** | Repositorio limpio, comando único, semillas fijas y resultados idénticos en clones limpios. Registro de 10 prompts con modelo, errores y decisiones. Pero la rúbrica pone en "insuficiente" no entregar el repositorio, y hoy es privado. |
| 5. Presentación y defensa (30) | **Bueno, con opción a excelente** | Identidad UTEM aplicada según el manual (colores, Calibri, logo). Exponen los dos, ambos con partes técnicas (8 y 9 láminas). Hay guion con 29 preguntas. Cubre el problema, las decisiones de diseño y la justificación de supuestos. La evidencia de cumplimiento ya no tiene lámina propia: queda repartida en las láminas y en la tabla del README, y la rúbrica pide los 4 puntos. Además, la defensa depende del ensayo, y la duración (≈ 25 min) puede superar la que fije el profesor. |

**Decisiones:**
- No se cambió la visibilidad del repositorio: es una decisión del dueño de la cuenta. Se informa como pendiente.
- Se respetaron los cambios hechos a mano en la presentación (por decisión del usuario) y se llevaron al generador
  para que regenerar no los borre.
- No se re-simuló nada: la sensibilidad a la tarifa es una cuenta con los costos de `economia.py`.

**Archivos:** `presentacion/Trabajo2_EFE_Alameda.pptx` (cambios del grupo y nota de la portada),
`presentacion/fuente/generar_presentacion.js`, `presentacion/guion-defensa.md`, `README.md`, `PLAN.md`,
`prompts/plan-prompts.md`, `prompts/registro-prompts.md`.
