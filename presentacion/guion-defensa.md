# Guion de defensa — Trabajo 2 INFB8091

Preguntas probables del profesor, con una respuesta corta y el dato que la respalda. Cada pregunta tiene un
responsable según quién presentó ese tema. Todas las cifras salen del `README.md` o de `resultados/`.

**Reparto de la presentación (18 láminas, ≈ 26 min según las notas del orador):**

| Láminas | Expone | Tema |
|---|---|---|
| 1–5 | Renato | Portada, problema, red de colas, decisiones de diseño, por qué no es M/M/s |
| 6–9 | Sebastián | Origen de los datos, λ, μ, T y s, implementación CIW y validación, calibración de *f* |
| 10–11 | Renato | Caso base (W, L, Wq, Lq, ρ) y cuello de botella del tren de 19:40 |
| 12–14 | Sebastián | Pruebas de carga, mejoras y antes/después |
| 15 | Renato | Economía |
| 16 | Sebastián | Sensibilidad de los supuestos |
| 17 | Renato | Evidencia de cumplimiento |
| 18 | Sebastián | Conclusiones y recomendación |

Si el tiempo es menor, se pueden saltar primero las láminas 4 (decisiones de diseño, ya resumidas en la 3) y 13
(la 14 tiene los números), manteniendo el equilibrio entre los dos.

**Regla para responder:** primero la respuesta en una frase, después el número que la respalda y la lámina donde está.
Si la pregunta es sobre un supuesto [S], decir que se puso a prueba en la sensibilidad (lámina 16).

---

## Renato: problema, modelo, resultados y economía

**1. ¿Por qué el modelo no se puede resolver con las fórmulas del ramo?**
Porque en la hora peak la boletería recibe más de lo que atiende: λ/(sμ) = 1,18 y M/M/2 da una fila infinita,
pero la fila real crece una hora y se vacía. Además el servicio no es exponencial, el andén tiene servidores que
aparecen y desaparecen con cada tren, y cada tren tiene capacidad finita con arrastre al siguiente.
*Dato:* M/M/2 con λ promedio da Wq = 9,6 min, M/G/2 da 5,7 y la simulación 7,2 ± 1,5 (lámina 5).

**2. ¿Dónde están las colas en serie y la cola con s ≥ 3?**
Boletería → torniquetes → andén en Rancagua, y torniquetes → andén en el Nos. Los torniquetes tienen s = 10
(Rancagua) y s = 6 (Nos); en los andenes, cada puerta es un servidor (6 y 8 por tren).
*Dato:* lámina 3, `01_red_colas.png`.

**3. ¿Qué significa que el andén tenga ρ = 0,29 si la gente espera 7,8 min?**
Que la espera del andén no la causa un servidor ocupado sino el horario del tren: el ρ del andén se mide solo
mientras hay puertas abiertas (ocupado / disponible). Los pasajeros esperan a que llegue el tren, no a una puerta.
*Dato:* Wq andén R 7,8 ± 1,1 min, L ≈ 196 personas, ρ 0,29 (lámina 10).

**4. ¿Cómo comprobaron que los indicadores son coherentes entre sí?**
Con la ley de Little: en la boletería L = λ·W = 1,00 × 9,0 ≈ 9,0, igual al L medido en el tiempo. Además, el M/M/3
en CIW da los mismos ρ, W, Wq, L y Lq que Erlang C, con errores de 1 % o menos (lámina 8).

**5. ¿Por qué dicen que el cuello de botella es el itinerario y no la boletería?**
Porque el componente que falla primero en la prueba de carga es el tren a Rancagua, ya con el 62 % de la demanda
actual; la boletería falla recién con la demanda actual (×1,0). Y la boletería solo la usa el 4 % de los pasajeros,
mientras el tren de 19:40 deja ≈ 488 personas abajo todos los días.
*Dato:* ≈ 1.000 pasajeros (22 %) no suben a su primer tren (láminas 11 y 12).

**6. ¿Por qué el tren de 19:40 se llena tanto?**
Porque entre 19:00 y 19:40 no sale ningún tren, justo en la hora peak (18:30–19:30), y llegan ≈ 32 pasajeros por
minuto. Durante 40 minutos se acumula la demanda de un tren y medio.
*Dato:* 1.205 quieren subir para 717 lugares, en el 100 % de las réplicas (lámina 11).

**7. ¿Los ingresos alcanzan para pagar sueldos y operación?**
Sí: con 30.000 pasajeros y una tarifa efectiva de $2.205, los ingresos son $66,15 M por día hábil, contra $45,03 M
de operación (trenes, boleteros, otro personal, equipos y comisión bancaria). El margen es 31,9 % hoy y 29,6 % con E4.
*Dato:* lámina 15, `economia_escenarios.csv`.

**8. ¿De dónde sale la tarifa efectiva de $2.205?**
De promediar las tarifas de la app EFE por tramo (San Bernardo; Buin Zoo–Hospital; Mostazal–Rancagua), horario
alto o bajo y tipo de pasajero, con una mezcla supuesta: 67 % general, 20 % estudiante, 8 % adulto mayor, 5 %
discapacidad; destinos 15/30/55 %; 65 % en horario alto. Está en `src/parametros.py` (`tarifa_efectiva_rancagua`).

**9. ¿La salida de las 19:20 se paga?**
Sí, en costo total: E4 cuesta $1,51 M/día más de operación y ahorra $2,11 M/día en tiempo de espera, así que
el costo total baja $0,59 M/día (≈ $148 M al año). Con 20 % más de demanda el ahorro sube a $2,31 M/día.
*Dato:* lámina 15.

**10. ¿Qué pasa si el costo por tren-km es mayor que $9.000?**
El margen sigue positivo hasta $13.600/tren-km en la situación actual y $13.100 con E4; hay una holgura de
≈ 45 %. *Dato:* panel derecho de `08_economia.png` (lámina 15).

**11. Si E6a cuesta más que E4, ¿por qué lo recomiendan?**
Porque con 20 % más de demanda E4 deja ≈ 270 pasajeros abajo cada día y E6a deja cero. E6a cuesta $3,54 M/día
más: el tiempo ahorrado no lo paga, así que es una decisión de nivel de servicio, no de costo. Lo decimos así en
la recomendación (lámina 18).

**12. ¿Qué evidencia tienen de que cumplen cada requisito?**
La lámina 17 cruza cada requisito del enunciado y de la rúbrica con la lámina donde se demuestra, y el README tiene
la misma tabla con los archivos del repositorio ("Dónde se cumple cada requisito").

**13. ¿EFE no recibe subsidio? ¿Tiene sentido hablar de margen?**
Evaluamos el margen operativo del servicio a Rancagua, no la empresa completa; es lo que pide el enunciado (que los
ingresos cubran sueldos y operación). EFE recibe transferencias del Estado, y eso está declarado en las
limitaciones del README.

## Sebastián: parámetros, CIW, carga, mejoras y sensibilidad

**14. ¿De dónde sale λ = 25 pax/min?**
30.000 pax/día [P] × 0,50 hacia el sur × 0,75 suben en Alameda × 0,40 en la punta = 4.500 pasajeros en 180 min
= 25 pax/min. Se reparte por bloques de 30 min con pesos 0,7 · 0,9 · 1,1 · 1,4 · 1,4 · 1,0 · 0,7; en el peak son
32,3 pax/min. *Dato:* lámina 7.

**15. ¿Por qué f = 4 % y no el 3 % que da la fórmula?**
Porque f no se observa: se calibró para reproducir la fila observada de 5 a 20 personas. Con 4 % la fila de la hora
peak es 9,6 ± 1,8 personas y el 87 % de las réplicas queda entre 5 y 20. La fórmula M/G/2 estacionaria sugiere 3 %,
pero subestima: el peak dura una hora y la fila no llega a régimen. *Dato:* lámina 9, `calibracion_fraccion_boleteria.csv`.

**16. ¿Por qué distribuciones triangulares y no exponenciales?**
Porque conocemos el mínimo, el valor más frecuente y el máximo observados (una recarga dura entre 0,5 y 4 min, casi
siempre 1), pero no tenemos una muestra grande para ajustar otra distribución. La triangular usa justo esa
información y tiene CV ≈ 0,5, mientras una exponencial supone CV = 1, que no corresponde a un trámite así.

**17. ¿Por qué la ventana de puertas es aleatoria?**
Porque se observa que el tren normalmente abre 15–20 min antes de salir, pero los atrasos son frecuentes y a veces
llega casi a la hora. En el rango solo llegan 5 trenes desde Rancagua, así que varios salen de cocheras y la hora de
llegada no se deduce del itinerario. Se modela Triangular(2; 15; 25) min, con 2 vías y U(2; 4) min de descenso.

**18. ¿Cuántas réplicas usaron y por qué?**
30 réplicas por escenario, con semillas fijas, para tener intervalos de confianza del 95 % con t de Student; por
ejemplo, Wq de la boletería es 7,2 ± 1,5 min. En las pruebas de carga usamos 10 réplicas por punto porque son
16 puntos × 8 escenarios. Las semillas son las mismas en todos los escenarios (números aleatorios comunes), así que
las diferencias entre escenarios no son ruido.

**19. ¿Cómo saben que la simulación en CIW está bien hecha?**
La validamos con un M/M/3 contra Erlang C: los cinco indicadores (ρ, Wq, W, Lq, L) tienen errores de 1 % o menos y
todos los valores teóricos quedan dentro del IC 95 % (lámina 8). Además el repositorio regenera todo con un solo
comando y da los mismos números en clones limpios.

**20. ¿Qué criterio usaron para decir que algo está saturado?**
Boletería: Wq > 10 min o fila > 20 personas, porque 10 min es el intervalo típico entre trenes y 20 es la fila más
larga observada. Torniquetes: Wq > 0,5 min o ρ peak ≥ 0,95. Trenes: ≥ 1 % de los pasajeros queda abajo, porque
dejar gente en el andén es una falla de servicio aunque sea poca. *Dato:* lámina 12.

**21. ¿Por qué evaluaron con 20 % más de demanda?**
Porque Rancagua pasó de 29.070 pax/día (jul-2025) a 30.670 (abr-2026), ≈ +7,4 % al año: a ese ritmo, +20 % llega
en unos 2,5 años. E4 empieza a dejar gente abajo sobre ×1,1 (en algo más de un año).

**22. ¿Por qué E6a y no E6b?**
Las dos dejan cero pasajeros abajo con ×1,2 y tienen el mismo costo total ($53,25 y $53,24 M/día). E6a cuesta
$0,88 M/día menos de operación y no necesita surcos nuevos en la vía (usa las mismas salidas con unidad doble);
E6b baja más el tiempo (8,3 vs 11,6 min) pero exige tres salidas más con solo 2 vías en Alameda.

**23. ¿Las conclusiones dependen de los supuestos?**
Movimos cada supuesto [S] a la vez, dos niveles cada uno, y re-simulamos. El cuello de botella (el tren a Rancagua)
y E6a con ×1,2 no cambian con ninguno. Importan tres: el perfil de demanda (el límite del tren hoy va de 0,52 a
0,67), *f* (con 3 % gana E3, que igual tiene la salida de 19:20) y el valor del tiempo. *Dato:* lámina 16.

**24. ¿Y si el valor del tiempo es menor que $3.000/h?**
E4 sigue siendo el más barato desde $2.170/h; el valor tendría que bajar un 28 % para que cambie. Entre $1.720 y
$2.170/h gana E1 (abrir las 4 boleterías) y bajo $1.720/h, no hacer nada. Aun así, la salida de 19:20 se
justifica por capacidad: sin ella ≈ 1.000 personas quedan abajo cada día.

**25. En el CSV de sensibilidad, con $2.000/h gana "Base", pero ustedes dicen E1. ¿Cuál es?**
E1. La re-simulación de la sensibilidad deja fuera E1 y E2 porque no tocan el itinerario; entre los 6 escenarios
re-simulados gana la situación actual. Pero el costo de E1 se calcula igual con los resultados de la sección 7.5, y
con $2.000/h es el más barato. Está explicado en la nota ¹ de la sección 7.6 del README.

**26. ¿Qué dato les gustaría medir para mejorar el modelo?**
El perfil de la demanda: cuántos pasajeros llegan por media hora. Es el supuesto que más mueve el límite del tren y
decide si E4 alcanza con la demanda actual (con otro perfil, E4 deja abajo entre 1,6 % y 3,3 %).

## Preguntas para cualquiera de los dos

**27. ¿Qué no modela el trabajo?**
No modela atrasos ni cancelaciones de salida, el abandono de la fila de boletería, ni que algunos pasajeros se
vayan en otro medio al ver el tren lleno. La demanda por bloque y la mezcla de tarifas son supuestos construidos
desde cifras diarias públicas, porque no hay conteos por hora (README, sección 9).

**28. ¿Cómo usaron el agente de codificación?**
Con prompts de trabajo preparados, cada uno con una lista ordenada de instrucciones para una etapa: plan, código
CIW, pruebas de carga y mejoras, ajustes, sensibilidad, limpieza del repositorio y presentación. Cada prompt está
registrado con lo que hizo el agente, los errores encontrados y las decisiones (`prompts/registro-prompts.md`).

**29. ¿Se puede reproducir todo?**
Sí: `pip install -r requirements.txt` y `python src/ejecutar_todo.py` regeneran todos los CSV y gráficos con
semillas fijas (≈ 7–9 min); dos corridas dan exactamente los mismos números. La sensibilidad es opcional
(`SIM_SENSIBILIDAD=1`, ≈ 25 min) porque exige mucha CPU.
