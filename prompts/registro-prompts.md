# Registro de prompts — Trabajo 2 INFB8091

Registro del trabajo con el agente de codificación, prompt por prompt, para la trazabilidad que pide la rúbrica
(criterio 4). Cada entrada indica el prompt textual, qué hizo el agente, qué archivos cambió y qué decisiones o
correcciones salieron de esa iteración.

- **Agente:** Claude Code (sesión en la nube, rama `claude/desempenio-sistemas-ufrn9y`)
- **Por qué este agente:** trabaja directo sobre el repositorio, ejecuta Python/CIW para validar y commitea cada paso.

**Criterio de registro:** solo se registran como prompts las instrucciones de trabajo (una seguidilla de
instrucciones que hace avanzar el trabajo). Las consultas cortas o de coordinación ("muéstrame el plan",
"pásame el archivo") no se registran.

| # | Fecha | Etapa | Resumen |
|---|---|---|---|
| 1 | 2026-12-01 | Planificación | Plan del trabajo y prototipo CIW |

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
