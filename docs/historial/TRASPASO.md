# Traspaso — Trabajo 2 INFB8091 (EFE Tren Nos, Estación Alameda)

Documento para continuar el trabajo en otro repositorio o chat. Lee primero este archivo, luego `PLAN.md`.

## Qué copiar al repositorio nuevo
Toda la carpeta `trabajo-2-efe/`:
- `PLAN.md`: plan completo (modelo, parámetros, economía, escenarios, presentación, calendario).
- `TRASPASO.md`: este archivo.
- `CLAUDE.md`: reglas para el agente (registrar prompts de trabajo). Copiarlo a la raíz del repo nuevo.
- `src/prototipo_validacion.py` y `requirements.txt` (`ciw==3.2.7`).
- `prompts/registro-prompts.md`: registro de prompts (continuar la numeración desde el #2).
- `enunciado/`: PDF del enunciado y de la rúbrica.

## Requisitos del enunciado
- Modelar un problema real con colas y estaciones de trabajo, usando Python **CIW**.
- Al menos **2 colas en serie** y al menos **una cola con s ≥ 3**.
- El modelo **no debe poder resolverse fácilmente con las fórmulas del ramo**.
- **Justificar el cálculo de los parámetros** de entrada (λ, μ, T, s, distribuciones).
- Obtener W, L, Wq, Lq, ρ y hacer **pruebas de carga para hallar límites máximos**.
- Analizar resultados, **proponer mejoras, re-simular** y presentar conclusiones.
- Pensar la dimensión económica: los ingresos deben cubrir sueldos y operación y dejar margen.
- Entregables: repositorio GitHub (fuentes y resultados), detalle de prompts, presentación con
  (1) problema, (2) decisiones de diseño, (3) evidencia de cumplimiento, (4) justificación de supuestos y cálculos.
- Exponen **todos** los integrantes. Usar el Manual de Identidad Visual de UTEM.

## Rúbrica (100 pts)
| Criterio | Pts |
|---|---|
| 1. Modelado y diseño (realismo, ≥2 colas en serie, s≥3, no trivial, viabilidad económica) | 20 |
| 2. Parámetros y simulación con CIW (justificación, W/L/Wq/Lq/ρ, pruebas de límite) | 20 |
| 3. Mejoras y re-simulación (cuellos de botella, comparación antes/después, conclusiones) | 20 |
| 4. Entregables técnicos (repo reproducible + registro de prompts) | 10 |
| 5. Presentación, justificación y defensa (todo el grupo, identidad UTEM) | 30 |

## Estado actual
- Hecho: plan, prototipo CIW validado, registro de prompts (#1), reglas del agente.
- Pendiente: código final (`parametros.py`, `modelo.py`, `simular.py`, `pruebas_carga.py`, `escenarios.py`,
  `graficos.py`), 30 réplicas con IC 95 %, validación contra M/M/3, modelo económico, escenarios de mejora,
  README, presentación UTEM.
- Fechas: el enunciado fijó entrega el jueves 3-dic-2026 y presentaciones el 3 y 4-dic. **Hoy es 8-dic**:
  confirmar con el profesor la fecha vigente.
- Datos por verificar (no los inventes): afluencia de Alameda en punta, tarifa de punta, frecuencia del
  Tren Nos, % de pasajeros que carga saldo, tiempos de carga y validación (idealmente medidos en terreno).

## Resultados del prototipo (caso base λ=45 pax/min)
Espera en cola (min): tótems 0,25 · torniquetes 0,02 · andén 2,29. Con λ=50 los tótems suben a 3,9 min;
con λ=70 los torniquetes llegan a 16,6 min. Cuello de botella: tótems (saturan cerca de λ≈50); torniquetes
cerca de λ≈65. Son valores del prototipo, no resultados finales.

## Trampas de CIW 3.2.7 (ya resueltas)
- `ciw.Schedule(numbers_of_servers=[...], shift_end_dates=[...])`. No existe `shifting_times`.
- `ciw.dists.Triangular(lower, mode, upper)`: el orden importa.
- La matriz de `routing` debe ser de `float` (`0.0`, `1.0`), no enteros.
- Descartar un periodo de calentamiento (warm-up) de 60 min antes de calcular métricas.
- Si un nodo no recibe clientes, `statistics.mean` falla: proteger con una lista vacía.

## Reglas de trabajo con el agente
- Registrar en `prompts/registro-prompts.md` solo los prompts de trabajo (seguidillas de instrucciones),
  no las consultas cortas ("muéstrame el plan"). Formato: número, fecha, etapa, prompt textual, qué hizo
  el agente, archivos tocados, decisiones y correcciones.
- Todo en español. Commitear el registro junto con los cambios que produjo cada prompt.

## Prompt sugerido para abrir el chat nuevo
> Continuamos el Trabajo 2 de Desempeño de Sistemas (UTEM). Lee `TRASPASO.md`, `PLAN.md`, `CLAUDE.md` y
> `enunciado/`. Sigue la rúbrica al pie de la letra. Primero implementa el código final de la simulación en
> `src/` con CIW, después las pruebas de carga y los escenarios de mejora. Registra los prompts de trabajo
> en `prompts/registro-prompts.md`.
