# Historial del trabajo

Archivos de las primeras etapas. Ya no se usan para correr la simulación ni para medir el avance, pero se guardan
porque el registro de prompts los cita (trazabilidad del flujo con el agente).

| Archivo | Qué era | Dónde se cita |
|---|---|---|
| `TRASPASO.md` | Documento de traspaso entre integrantes y chats antes del rediseño v2: requisitos del enunciado, rúbrica y prompt para continuar | Prompt #2 del registro ("Lee TRASPASO.md…") |
| `prototipo_validacion.py` | Prototipo de la v1 (red de 3 nodos solo del Tren Nos, llegadas exponenciales, andén con `ciw.Schedule`) para comprobar que el diseño era estable y se saturaba al subir la carga | Prompt #1 del registro; reemplazado por `src/` desde el prompt #3 |

Se movieron aquí en el prompt #8 (desde la raíz y desde `src/`). El prototipo todavía corre solo
(`python docs/historial/prototipo_validacion.py`), pero sus números no se usan en ningún resultado.
