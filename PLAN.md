# Plan — Trabajo 2 INFB8091: simulación de colas en EFE (Tren Nos, Estación Alameda)

Entrega: **jueves 3-dic-2026, 23:59**. Presentación: jueves 3 o viernes 4 (si es jueves, entregar antes).

## 1. Problema

Flujo de pasajeros en la **Estación Alameda del Tren Nos (EFE Central)** en la **punta tarde (18:00–20:00)**,
desde que entran a la estación hasta que suben al tren. Pregunta: ¿cuántos tótems, torniquetes y qué
frecuencia de trenes se necesitan para que la espera sea aceptable y el servicio siga siendo rentable?

## 2. Modelo (red de colas)

```
 llegadas λ ──┬─ 10 % ─► [1] Tótems carga/boletería (s=3) ─┐
              └─ 90 % ───────────────────────────────────► [2] Torniquetes (s=4) ─► [3] Andén → tren ─► sale
```

| Nodo | Qué es | s | Servicio | Por qué |
|---|---|---|---|---|
| 1 | Tótems de carga / boletería | **3** | Triangular(15 s, 27 s, 60 s) | Cumple “≥1 cola con s≥3”; sólo una fracción carga saldo |
| 2 | Torniquetes de validación | 4 | Triangular(2 s, 3 s, 7 s) | Segunda cola en serie |
| 3 | Andén / embarque | 16 puertas, **sólo mientras el tren está detenido** (1 min cada 6 min) | Uniforme(1,2 s – 2,4 s) | Servidor intermitente con `ciw.Schedule` |

**Requisitos del enunciado que cumple:**
- ≥ 2 colas en serie: 1 → 2 → 3.
- ≥ 1 cola con s ≥ 3: tótems (3), torniquetes (4), andén (16).
- **No resoluble con fórmulas del ramo**: servicio no exponencial (G), ruteo probabilístico, servidor que
  aparece y desaparece (tren), llegadas variables en la punta (`PoissonIntervals`). Ninguna fórmula M/M/s lo cubre.

## 3. Parámetros y su justificación (rúbrica criterio 2)

| Parámetro | Valor base | Justificación / fuente a citar |
|---|---|---|
| λ | 45 pax/min (2.700 pax/h) en punta | Afluencia Tren Nos (Memoria Anual EFE, datos.gob.cl); Alameda es la estación de mayor flujo. **Verificar cifra** |
| % que carga saldo | 10 % | Mayoría usa bip con saldo; supuesto declarado, se sensibiliza 5–20 % |
| μ tótem | ~2 pax/min (media 34 s) | Medición en terreno con cronómetro (ideal: 20–30 observaciones) |
| μ torniquete | ~15 pax/min (media 4 s) | Medición en terreno / ficha del equipo |
| Headway T | 6 min punta | Itinerario Tren Nos (efe.cl). **Verificar** |
| Detención (dwell) | 1 min | Observación en andén |
| T simulación | 240 min, 60 min de warm-up, 30 réplicas | Estado estable + intervalos de confianza |

Medir en terreno aunque sean pocas observaciones vale mucho en la defensa.

## 4. Simulación con CIW

Archivos a crear en `src/`:
- `parametros.py` — todos los parámetros en un solo lugar (con comentario de su fuente).
- `modelo.py` — construye la red CIW.
- `simular.py` — corre 30 réplicas, calcula por nodo y total: **λ efectiva, ρ, L, Lq, W, Wq** (+ IC 95 %).
- `pruebas_carga.py` — barre λ de 30 a 80 pax/min hasta encontrar el **límite de saturación**.
- `escenarios.py` — compara base vs mejoras.
- `graficos.py` — Wq vs λ, ρ por nodo, antes/después → `resultados/`.

Validación: correr un caso M/M/3 simple y comparar con la fórmula analítica (demuestra que el modelo está bien hecho).

Prototipo ya validado (`src/prototipo_validacion.py`):

| λ (pax/min) | Wq tótems | Wq torniquetes | Wq andén |
|---|---|---|---|
| 45 (base) | 0,25 min | 0,02 | 2,29 |
| 50 | 3,9 | 0,03 | 2,31 |
| 60 | 24,8 | 0,13 | 2,33 |
| 70 | 41,2 | 16,6 | 2,32 |

→ El cuello de botella son los **tótems** (se saturan cerca de λ≈50); los torniquetes cerca de λ≈65.
La espera en andén (~T/2) la domina la frecuencia del tren.

## 5. Dimensión económica (rúbrica criterio 1)

- **Ingresos**: λ × tarifa punta (≈ $800 CLP, verificar en efe.cl) → ≈ $2,2 MM CLP por hora punta en Alameda.
- **Costos**: sueldos (boletero, guardias, supervisor), arriendo/mantención de tótems y torniquetes,
  costo por viaje-tren (energía, conductor, mantención por tren-km).
- **Costo de la espera**: horas de espera × precio social del tiempo (MDSF, ~$3.000 CLP/h, verificar).
- Función objetivo del ramo: **Costo total = costo de servicio + costo de espera**, minimizado por escenario.

## 6. Mejoras y re-simulación (rúbrica criterio 3)

| Escenario | Cambio | Qué se espera |
|---|---|---|
| A | +1 tótem (s=4) | Elimina el cuello de botella; costo bajo |
| B | Carga digital (app) → % que carga baja a 5 % | Mismo efecto sin hardware |
| C | +1 torniquete | Sube el límite máximo de λ |
| D | Headway 6 → 4 min | Baja Wq del andén; costo alto por viaje |
| E | A + C combinados | Mejor relación costo/beneficio |

Para cada uno: tabla antes/después de W, Wq, ρ, nuevo límite de λ, y costo total. Conclusión = escenario
recomendado con números.

## 7. Entregables (rúbrica criterio 4)

```
trabajo-2-efe/
├── README.md            cómo instalar y correr (pip install -r requirements.txt; python src/simular.py)
├── requirements.txt
├── src/                 código
├── resultados/          CSV + gráficos generados
├── prompts/registro-prompts.md   cada prompt usado, con fecha, objetivo y resultado
└── presentacion/        diapositivas (PDF)
```

Ojo: el repo `Personal` es privado — hay que dar acceso al profesor o crear un repo aparte para la entrega.

## 8. Presentación (rúbrica criterio 5, 30 pts — el más importante)

Identidad visual UTEM (azul y verde institucional, logo, tipografía del manual). ~12–14 láminas:

1. Portada (integrantes)
2. **Problema**: Tren Nos, Estación Alameda, punta tarde
3. Diagrama de la red de colas
4. **Decisiones de diseño** y por qué no es M/M/s
5. **Parámetros y justificación** (tabla + fuentes)
6. Modelo económico
7. Implementación CIW (fragmento de código)
8. Resultados base: W, L, Wq, Lq, ρ por nodo
9. Pruebas de carga: gráfico Wq vs λ y límite máximo
10. Cuello de botella
11. Mejoras y re-simulación: antes/después
12. Costo total por escenario → recomendación
13. **Evidencia de cumplimiento** (checklist requisitos ↔ lámina)
14. Conclusiones

Repartir láminas entre todos los integrantes y preparar respuestas a preguntas típicas:
¿por qué esas distribuciones?, ¿de dónde sale λ?, ¿por qué no M/M/s?, ¿cuántas réplicas y por qué?,
¿la mejora se paga sola?

## 9. Calendario

| Cuándo | Tarea |
|---|---|
| Lun 1-dic | Plan, prototipo validado ✅ · buscar datos EFE (afluencia, tarifas, frecuencia) |
| Mar 2-dic | Código final, réplicas, pruebas de carga, escenarios, gráficos, modelo económico |
| Mié 3-dic (mañana) | Presentación UTEM, README, registro de prompts, ensayo |
| Mié 3-dic 23:59 | **Entrega** (antes si presentan el jueves) |
| Jue 3 / Vie 4 | Presentación |
