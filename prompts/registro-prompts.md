# Registro de prompts — Trabajo 2 INFB8091

Registro del trabajo con el agente de codificación, prompt por prompt, para la trazabilidad que pide la rúbrica
(criterio 4). Cada entrada indica el prompt textual, qué hizo el agente, qué archivos cambió y qué decisiones o
correcciones salieron de esa iteración.

- **Agente:** Claude Code (sesión en la nube, rama `claude/desempenio-sistemas-ufrn9y`)
- **Por qué este agente:** trabaja directo sobre el repositorio, ejecuta Python/CIW para validar y commitea cada paso.
- **Desde el prompt #2:** Claude Code (app de escritorio) sobre el repositorio local `trabajo-2-efe`, rama `main`.

**Criterio de registro:** solo se registran como prompts las instrucciones de trabajo (una seguidilla de
instrucciones que hace avanzar el trabajo). Las consultas cortas o de coordinación ("muéstrame el plan",
"pásame el archivo") no se registran.

| # | Fecha | Etapa | Resumen |
|---|---|---|---|
| 1 | 2026-12-01 | Planificación | Plan del trabajo y prototipo CIW |
| 2 | 2026-12-08 | Rediseño del modelo | PLAN.md v2: se suma el tren a Rancagua, datos observados, demanda, calibración y economía de día completo |

---

## 1 · 2026-12-01 · Planificación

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

**Correcciones durante la iteración** (errores de API de CIW 3.2.7):
- `ciw.Schedule` usa `shift_end_dates`, no `shifting_times`.
- `Triangular(lower, mode, upper)`: el orden de los argumentos estaba mal.
- La matriz de ruteo debe ser de `float` (`0.0`, `1.0`), no enteros.
- Primer intento con 20 % de pasajeros a tótems y atención media de 48 s → tótems saturados ya con λ=30.
  Se ajustó a 10 % y media de ~34 s (más realista: la mayoría llega con saldo en la bip).

**Resultado:** con λ=45 pax/min el sistema es estable; los tótems se saturan cerca de λ≈50 (cuello de botella) y
los torniquetes cerca de λ≈65.

**Archivos:** `PLAN.md`, `src/prototipo_validacion.py`, `requirements.txt`, `prompts/registro-prompts.md`.

---

## 2 · 2026-12-08 · Rediseño del modelo (solo plan, sin código)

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
3. Hizo las cuentas fuera del repositorio (script de borrador, no es código del trabajo): λ de cada servicio desde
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

**Archivos:** `PLAN.md`, `prompts/registro-prompts.md`.
