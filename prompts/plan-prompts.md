# Plan de prompts — Trabajo 2 INFB8091

Borradores de los próximos prompts de trabajo, en el orden en que conviene darlos. Cada uno se copia completo al
agente. Cuando se ejecuta, se registra en `prompts/registro-prompts.md` con el número que corresponda y se marca
aquí como hecho. Se pueden ajustar antes de usarlos.

## Estado según la rúbrica (al 9-dic-2026)

| Criterio | Pts | Hecho (prompts #1–#8) | Falta | Prompt |
|---|---|---|---|---|
| 1. Modelado y diseño | 20 | Red de 5 nodos con colas en serie, s ≥ 3 (torniquetes y puertas), demostración de que no es M/M/s, economía con margen positivo | Nada obligatorio | — |
| 2. Parámetros y CIW | 20 | Origen de cada parámetro, validación M/M/3, calibración de *f*, W/L/Wq/Lq/ρ, pruebas de carga con límites, sensibilidad de los supuestos [S] (las conclusiones resisten; importan el perfil de demanda, *f* y el valor del tiempo) | Nada obligatorio (opcional: datos de terreno, prompt 9) | ✅ 6–7 |
| 3. Mejoras y re-simulación | 20 | E1–E6 con ×1,0 y ×1,2, antes/después, nuevos cuellos de botella, recomendación con costos | Nada obligatorio | — |
| 4. Repo y prompts | 10 | Comando único, semillas fijas, README con tabla de cumplimiento, registro #1–#8 completo, archivos históricos en `docs/historial/`. Reproducibilidad comprobada en clones limpios (Python 3.12 y 3.15, resultados idénticos) | Nada obligatorio. El enlace al repositorio va con la entrega (prompt 11) | ✅ 8 |
| 5. Presentación y defensa | 30 | Presentación UTEM de 17 láminas (Renato 8, Sebastián 9), notas del orador y guion por lámina con 29 preguntas (prompts #9 y #10 del registro) | Ensayar y ajustar al tiempo que indique el profesor | ✅ 10 |

## Lista

| # | Etapa | Estado |
|---|---|---|
| 6 | Sensibilidad de los supuestos | ✅ Hecho (registro #6): código y umbral del valor del tiempo |
| 7 | Ejecución de la sensibilidad | ✅ Hecho (registro #7): corrida completa, tornado y resultados en README 7.6 |
| 8 | Repositorio limpio y trazabilidad | ✅ Hecho (registro #8): archivos históricos movidos, README contrastado con los CSV, tabla de cumplimiento, clon limpio idéntico |
| 9 | Datos de terreno (opcional) | Pendiente, depende de que alguien vaya a la estación. Prioridad: conteo de pasajeros por media hora (el perfil de demanda es el supuesto que más importa) |
| 10 | Presentación UTEM y guion de defensa | ✅ Hecho (registro #9): presentación .pptx con notas del orador y guion de defensa con 29 preguntas (17 láminas tras los ajustes del grupo) |
| 11 | Revisión final contra la rúbrica y entrega | ✅ Hecho (registro #10). Falta hacer público el repositorio o invitar al profesor (hoy es privado) |

---

## Prompt 6 · Sensibilidad de los supuestos (✅ hecho, registro #6; ejecutado en el #7)

**Objetivo:** reforzar el criterio 2 ("justifica rigurosamente los parámetros") y la defensa. Hoy solo el costo por
tren-km tiene sensibilidad; los supuestos de las colas no.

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

---

## Prompt 8 · Repositorio limpio y trazabilidad (✅ hecho, registro #8; la versión ejecutada está en el registro)

**Objetivo:** que el repositorio quede "limpio, bien estructurado y 100 % reproducible" (criterio 4, nivel excelente).

> Deja el repositorio listo para entregar.
>
> 1. Revisa qué archivos no se usan, por ejemplo `src/prototipo_validacion.py` y los `.gitkeep`. Propón qué borrar o mover antes de hacerlo y explícamelo.
> 2. README: revisa que la estructura de carpetas, los comandos, los tiempos de ejecución y las versiones probadas (Python 3.12 y 3.15) coincidan con el repositorio real, y que cada tabla coincida con los CSV de `resultados/`.
> 3. Registro de prompts: actualiza el encabezado con el agente y el repositorio que se usan desde el prompt #6, y revisa que cada entrada tenga prompt, qué hizo el agente, archivos, errores y decisiones.
> 4. Agrega al README una tabla corta "requisito del enunciado → dónde se cumple" (archivo, sección o gráfico).
> 5. Corre `ejecutar_todo.py` desde un clon limpio y confirma que los resultados son idénticos.
>
> Registra este prompt y commitea sin hacer push.

---

## Prompt 9 · Datos de terreno (opcional)

**Objetivo:** convertir supuestos [S] en datos observados [O] (sección 9 de PLAN.md). Solo si alguien del grupo va a
la estación; completar los valores entre corchetes antes de usarlo.

> Un integrante fue a Estación Alameda el [día] entre las [hora] y las [hora]. Datos observados:
>
> * Torniquetes del Tren Nos: [cantidad]. Torniquetes de Rancagua: [cantidad].
> * Puertas por tren: Rancagua [cantidad], Nos [cantidad].
> * Tiempos de recarga en boletería (min): [lista de ~20 valores].
> * Tiempos de validación en torniquete (s): tarjeta EFE [lista], bip! [lista], tarjeta bancaria [lista].
> * Largo de la fila de boletería y hora de apertura de puertas de cada tren: [tabla].
> * ¿El tren de las 19:40 dejó gente abajo? [sí/no, cuántos aproximadamente].
>
> Actualiza `parametros.py` cambiando la etiqueta de [S] a [O] donde corresponda, ajusta las distribuciones a los datos (justifica la elección) y recalibra *f* si cambian los tiempos de recarga. Vuelve a correr `ejecutar_todo.py`, compara los resultados nuevos con los anteriores en una tabla y actualiza README y PLAN.md. Registra este prompt y commitea sin hacer push.

---

## Prompt 10 · Presentación UTEM y guion de defensa (✅ hecho, registro #9)

**Objetivo:** criterio 5 (30 pts). Va al final, cuando el código y los resultados estén cerrados. Completar los
datos entre corchetes antes de usarlo.

> Ahora la presentación. El código y los resultados ya están cerrados.
>
> 1. Arma la presentación siguiendo la sección 11 de PLAN.md (~15 láminas), con el Manual de Identidad Visual de UTEM (https://www.utem.cl/universidad/presentacion/identidad/, es el enlace del enunciado): colores, tipografía y uso del logo. Debe cubrir los 4 puntos que exige el enunciado: el problema, las decisiones de diseño, la evidencia de cumplimiento de cada requisito (y de los objetivos de aprendizaje: parámetros λ, μ, T, s, uso de CIW, indicadores W, L, Wq, Lq, ρ, mejoras) y la justificación de supuestos y cálculos, incluida la sensibilidad (README 7.6).
> 2. Usa los gráficos de `resultados/` y los números del README. Ninguna cifra puede salir de otro lado.
> 3. Somos 2 integrantes: Renato Moyano y Sebastián Ramírez. Reparte las láminas en forma equilibrada (los dos tienen que exponer partes técnicas, no solo uno la introducción) e indica quién presenta cada una.
> 4. Escribe un guion de defensa en `presentacion/`: las preguntas probables (las de PLAN.md sección 11, las de la sensibilidad y otras que se te ocurran) con una respuesta corta y el dato que la respalda, repartidas entre los dos.
> 5. Guarda la presentación en `presentacion/` como PowerPoint (.pptx), con notas del orador en cada lámina.
>
> Registra este prompt y commitea sin hacer push.

---

## Prompt 11 · Revisión final contra la rúbrica y entrega (✅ hecho, registro #10)

> Revisión final antes de entregar. Revisa el repositorio y la presentación contra `enunciado/rubrica-trabajo-2.pdf`, criterio por criterio, y dime qué nivel alcanzaría cada uno (excelente, bueno, suficiente) y por qué. Corrige lo que se pueda arreglar sin rehacer la simulación. Confirma que el repositorio es accesible para el profesor y que el README tiene el enlace a la presentación. Registra este prompt, commitea y haz push.
