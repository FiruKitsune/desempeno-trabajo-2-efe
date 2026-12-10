# Guion de la presentación — Trabajo 2 INFB8091

Ordenado por lámina. En cada una: **quién expone**, **qué dice** (es el mismo texto de las notas del orador del
.pptx) y **qué puede preguntar el profe** sobre esa lámina, con la respuesta. Responde las preguntas quien expuso
esa lámina. Todas las cifras salen del `README.md` o de `resultados/`.

## Resumen

| Lámina | Tema | Expone | Tiempo |
|---|---|---|---|
| 1 | Colas en Estación Alameda | Renato | 1 min |
| 2 | El problema | Renato | 1,5 min |
| 3 | La red de colas | Renato | 1,5 min |
| 4 | Decisiones de diseño | Renato | 1,5 min |
| 5 | ¿Por qué no basta una fórmula? | Renato | 1,5 min |
| 6 | De dónde sale cada dato | Sebastián | 1,5 min |
| 7 | Parámetros de entrada: λ, μ, T y s | Sebastián | 1,5 min |
| 8 | Implementación en CIW y validación | Sebastián | 1,5 min |
| 9 | Calibración: ¿cuántos recargan? | Sebastián | 1,5 min |
| 10 | Caso base: W, L, Wq, Lq y ρ | Renato | 1,5 min |
| 11 | El cuello de botella es el itinerario | Renato | 1,5 min |
| 12 | Pruebas de carga: límites máximos | Sebastián | 1,5 min |
| 13 | Mejoras propuestas y re-simuladas | Sebastián | 1,5 min |
| 14 | Antes y después | Sebastián | 1,5 min |
| 15 | Economía: ¿se paga la mejora? | Renato | 1,5 min |
| 16 | ¿Dependen las conclusiones de los supuestos? | Sebastián | 1,5 min |
| 17 | Evidencia de cumplimiento | Renato | 1 min |
| 18 | Conclusiones y recomendación | Sebastián | 1,5 min |

Renato expone 9 láminas (≈ 12,5 min) y Sebastián 9 (≈ 13,5 min): ≈ 26 min en total.
Si el profe da menos tiempo, se saltan primero la **lámina 4** (decisiones de diseño, ya resumidas en la 3) y la
**lámina 13** (la 14 tiene los números), y así los dos siguen exponiendo lo mismo.

**Cómo responder una pregunta:** primero la respuesta en una frase, después el número que la respalda y la lámina
donde está. Si la pregunta es sobre un supuesto [S], decir que se puso a prueba en la sensibilidad (lámina 16).

---

## Lámina 1 · Colas en Estación Alameda

**Expone: Renato** · ≈ 1 min

**Renato dice:**

> Buenos días. Somos Renato Moyano y Sebastián Ramírez. Modelamos las colas de la Estación Alameda en la punta de la tarde de un día hábil, para los dos servicios que salen de ahí hacia el sur: el Tren Nos y el Alameda–Rancagua.
>
> Usamos la librería CIW de Python, como pide el enunciado. La presentación sigue los cuatro puntos exigidos: el problema, las decisiones de diseño, la evidencia de que cumplimos cada requisito y la justificación de los supuestos y cálculos.
>
> Yo presento el problema, el modelo, los resultados del caso base, la economía y la evidencia de cumplimiento; Sebastián presenta los parámetros, la implementación en CIW, las pruebas de carga, las mejoras, la sensibilidad y las conclusiones.

*Sin preguntas previstas para esta lámina.*

---

## Lámina 2 · El problema

**Expone: Renato** · ≈ 1,5 min

**Renato dice:**

> El sistema real: en la tarde, quien sale de Alameda hacia Rancagua puede hacer hasta tres filas. Primero la boletería, solo si necesita recargar; hay 4 boleterías pero en la práctica atienden 2. Después los torniquetes: el Nos y Rancagua tienen accesos y tarjetas separados. Y al final el andén, donde se espera a que el tren abra puertas.
>
> El dato clave es que el itinerario a Rancagua es irregular: hay salidas cada 5 minutos y huecos de 40. El Tren Nos, en cambio, sale cada 6 minutos.
>
> La demanda: el servicio a Rancagua tuvo un récord de 30.670 pasajeros en un día en abril de 2026; usamos 30.000.
>
> La pregunta que respondemos está en el recuadro: cuántas boleterías abrir, si conviene la tarjeta bancaria o una salida extra a las 19:20, y qué capacidad hace falta, hoy y con 20 % más de demanda, sin perder el margen del servicio.

*Sin preguntas previstas para esta lámina.*

---

## Lámina 3 · La red de colas

**Expone: Renato** · ≈ 1,5 min

**Renato dice:**

> Así modelamos el sistema: una red de 5 nodos en dos subredes independientes, porque los accesos del Nos y de Rancagua están separados.
>
> En Rancagua hay tres colas en serie: boletería, torniquetes y andén. En el Nos, dos: torniquetes y andén. Eso cumple el requisito de al menos dos colas en serie.
>
> El requisito de al menos una cola con 3 o más servidores lo cumplen los torniquetes, con 10 en Rancagua y 6 en el Nos, y los andenes, donde cada puerta del tren es un servidor.
>
> Hay 4 clases de pasajero: quien recarga en boletería (4 % de los de Rancagua), quien ya tiene su tarjeta EFE cargada, quien paga con tarjeta bancaria (10 %) y los del Nos.
>
> Abajo están los tiempos de servicio de la subred de Rancagua; el detalle de cada parámetro lo explica Sebastián más adelante.

**Si el profe pregunta (responde Renato):**

- **¿Dónde están las colas en serie y la cola con s ≥ 3?**  
  Boletería → torniquetes → andén en Rancagua, y torniquetes → andén en el Nos. Los torniquetes tienen s = 10 (Rancagua) y s = 6 (Nos); en los andenes, cada puerta es un servidor (6 y 8 por tren). *Dato:* lámina 3, `01_red_colas.png`.

---

## Lámina 4 · Decisiones de diseño

**Expone: Renato** · ≈ 1,5 min

**Renato dice:**

> Estas son las seis decisiones de diseño más importantes y por qué las tomamos.
>
> Uno: la demanda no es constante; sube hasta un peak entre 18:30 y 19:30. Por eso usamos llegadas Poisson por bloques de media hora.
>
> Dos: los tiempos de servicio no son exponenciales: una recarga dura entre medio minuto y 4, con moda de 1 minuto; por eso triangular.
>
> Tres, la más importante: el andén. El "servidor" es la puerta del tren, y solo existe cuando el tren está en el andén con las puertas abiertas. Lo implementamos con un ciw.Schedule distinto en cada réplica.
>
> Cuatro: el tren tiene capacidad finita; si no cabes, te quedas abajo y esperas el siguiente.
>
> Cinco: la hora en que el tren abre puertas es aleatoria, porque hay atrasos y solo hay 2 vías.
>
> Seis: medimos de 17:30 a 20:30 después de un calentamiento, con 30 réplicas e intervalos de confianza del 95 %.

**Si el profe pregunta (responde Renato):**

- **¿Por qué distribuciones triangulares y no exponenciales?**  
  Porque conocemos el mínimo, el valor más frecuente y el máximo observados (una recarga dura entre 0,5 y 4 min, casi siempre 1), pero no tenemos una muestra grande para ajustar otra distribución. La triangular usa justo esa información y tiene CV ≈ 0,5, mientras una exponencial supone CV = 1, que no corresponde a un trámite así.

- **¿Por qué la ventana de puertas es aleatoria?**  
  Porque se observa que el tren normalmente abre 15–20 min antes de salir, pero los atrasos son frecuentes y a veces llega casi a la hora. En el rango solo llegan 5 trenes desde Rancagua, así que varios salen de cocheras y la hora de llegada no se deduce del itinerario. Se modela Triangular(2; 15; 25) min, con 2 vías y U(2; 4) min de descenso.

- **¿Cuántas réplicas usaron y por qué?**  
  30 réplicas por escenario, con semillas fijas, para tener intervalos de confianza del 95 % con t de Student; por ejemplo, Wq de la boletería es 7,2 ± 1,5 min. En las pruebas de carga usamos 10 réplicas por punto porque son 16 puntos × 8 escenarios. Las semillas son las mismas en todos los escenarios (números aleatorios comunes), así que las diferencias entre escenarios no son ruido.

---

## Lámina 5 · ¿Por qué no basta una fórmula?

**Expone: Renato** · ≈ 1,5 min

**Renato dice:**

> El enunciado pide que el modelo no se pueda resolver fácilmente con las fórmulas del ramo. Lo comprobamos con la boletería, que es la cola más parecida a un M/M/s.
>
> Con el λ promedio, la fórmula da un número que depende de cuál se elija: M/M/2 da 9,6 minutos y M/G/2 da 5,7. Con el λ de la hora peak, la utilización es 1,18: la fórmula da infinito.
>
> La simulación da 7,2 minutos de espera promedio, con intervalo de confianza. La fila real no es infinita: crece durante la hora peak y se vacía cuando baja la demanda. El gráfico de abajo lo muestra bloque a bloque: la fila va atrasada respecto de la demanda, un efecto transitorio que ninguna fórmula estacionaria captura.
>
> Y eso es solo la boletería: los andenes, con servidores que aparecen y desaparecen y capacidad finita, no tienen fórmula cerrada.

**Si el profe pregunta (responde Renato):**

- **¿Por qué el modelo no se puede resolver con las fórmulas del ramo?**  
  Porque en la hora peak la boletería recibe más de lo que atiende: λ/(sμ) = 1,18 y M/M/2 da una fila infinita, pero la fila real crece una hora y se vacía. Además el servicio no es exponencial, el andén tiene servidores que aparecen y desaparecen con cada tren, y cada tren tiene capacidad finita con arrastre al siguiente. *Dato:* M/M/2 con λ promedio da Wq = 9,6 min, M/G/2 da 5,7 y la simulación 7,2 ± 1,5 (lámina 5).

---

## Lámina 6 · De dónde sale cada dato

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> Ahora la justificación de los parámetros. Cada dato del modelo lleva una etiqueta de origen.
>
> P: fuentes públicas, como la prensa con el récord de pasajeros o la capacidad de los trenes. A: la app oficial de EFE, de donde sacamos el itinerario y las tarifas. O: observación directa, porque uno de nosotros viaja a diario entre Rancagua y Alameda; de ahí salen las 2 boleterías atendiendo, la fila de 5 a 20 personas y la ventana de puertas. S: supuestos del grupo, marcados en amarillo, que después ponemos a prueba en la sensibilidad. Y C: calculados o calibrados, como la fracción que recarga, que no se puede observar y la calibramos con la fila.
>
> En la tabla están los más importantes; el detalle completo con todas las cuentas está en el README y en src/parametros.py.

*Sin preguntas previstas para esta lámina.*

---

## Lámina 7 · Parámetros de entrada: λ, μ, T y s

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> Estos son los parámetros que pide el enunciado: λ, μ, T y s.
>
> λ: partimos de 30.000 pasajeros diarios a Rancagua. La mitad va hacia el sur, el 75 % sube en Alameda y el 40 % de esos viaja en la punta de la tarde. Eso da 4.500 pasajeros en 180 minutos: 25 pasajeros por minuto en promedio. Para el Nos, la misma lógica da 36,5.
>
> Ese promedio se reparte por bloques de media hora con un perfil que tiene su peak entre 18:30 y 19:30, como se ve en el gráfico: en el peak llegan 32 pasajeros por minuto a Rancagua.
>
> μ: es el inverso del tiempo medio de servicio. Una recarga dura en promedio 1,83 minutos; una validación, 2,7 segundos.
>
> s: 2 boleterías, 10 y 6 torniquetes, y 6 u 8 puertas por tren.
>
> T: medimos 180 minutos, de 17:30 a 20:30, después de media hora de calentamiento.

**Si el profe pregunta (responde Sebastián):**

- **¿De dónde sale λ = 25 pax/min?**  
  30.000 pax/día [P] × 0,50 hacia el sur × 0,75 suben en Alameda × 0,40 en la punta = 4.500 pasajeros en 180 min = 25 pax/min. Se reparte por bloques de 30 min con pesos 0,7 · 0,9 · 1,1 · 1,4 · 1,4 · 1,0 · 0,7; en el peak son 32,3 pax/min. *Dato:* lámina 7.

---

## Lámina 8 · Implementación en CIW y validación

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> La implementación está en src/modelo.py y src/simulacion.py. A la izquierda está lo central: la red se arma con ciw.create_network, con llegadas PoissonIntervals, servicios triangulares y uniformes, y ruteo para las 4 clases. El truco del andén es el ciw.Schedule: en cada tramo de tiempo, el número de servidores es la cantidad de puertas si el próximo tren está abierto, y cero si no.
>
> Antes de usar el modelo lo validamos. Simulamos en CIW un M/M/3, que sí tiene fórmula, y lo comparamos con Erlang C. Los cinco indicadores, ρ, Wq, W, Lq y L, tienen errores de 1 % o menos y todos los valores teóricos quedan dentro del intervalo de confianza. Con eso sabemos que el simulador y nuestra forma de medir están bien.

**Si el profe pregunta (responde Sebastián):**

- **¿Cómo saben que la simulación en CIW está bien hecha?**  
  La validamos con un M/M/3 contra Erlang C: los cinco indicadores (ρ, Wq, W, Lq, L) tienen errores de 1 % o menos y todos los valores teóricos quedan dentro del IC 95 % (lámina 8). Además el repositorio regenera todo con un solo comando y da los mismos números en clones limpios.

---

## Lámina 9 · Calibración: ¿cuántos recargan?

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> Un parámetro que no se puede observar es la fracción de pasajeros que pasa por la boletería: no hay datos de cuántos recargan. Lo que sí observamos es la fila: en la tarde tiene entre 5 y 20 personas.
>
> Entonces calibramos: simulamos distintos valores de f, de 3 % a 4,5 %, con 30 réplicas cada uno, y miramos el largo de la fila en la hora peak. Con f igual a 4 %, la fila promedio es 9,6 personas, justo al centro de lo observado, y el 87 % de las réplicas queda entre 5 y 20.
>
> Eso equivale a que 1 de cada 25 pasajeros recarga, unas 180 recargas en la punta, que es coherente con viajeros diarios que recargan por semana o por mes.
>
> Un detalle importante para la defensa: la fórmula M/G/2 sugería 3 %. Subestima porque el peak dura solo una hora y la fila nunca llega a régimen estacionario.

**Si el profe pregunta (responde Sebastián):**

- **¿Por qué f = 4 % y no el 3 % que da la fórmula?**  
  Porque f no se observa: se calibró para reproducir la fila observada de 5 a 20 personas. Con 4 % la fila de la hora peak es 9,6 ± 1,8 personas y el 87 % de las réplicas queda entre 5 y 20. La fórmula M/G/2 estacionaria sugiere 3 %, pero subestima: el peak dura una hora y la fila no llega a régimen. *Dato:* lámina 9, `calibracion_fraccion_boleteria.csv`.

---

## Lámina 10 · Caso base: W, L, Wq, Lq y ρ

**Expone: Renato** · ≈ 1,5 min

**Renato dice:**

> Estos son los indicadores del caso base, promedio de 30 réplicas, en la ventana de 17:30 a 20:30.
>
> La boletería es la estación más cargada: en la hora peak su utilización es 0,98. Un pasajero que recarga espera 7,2 minutos en promedio en la fila, y uno de cada veinte espera más de 16. La fila promedio es de 7 personas.
>
> Los torniquetes no son problema: están ocupados menos del 35 % del tiempo y casi nadie espera.
>
> En el andén de Rancagua la espera promedio es de 7,8 minutos y hay unas 195 personas esperando en promedio. Pero esa espera no es por un servidor ocupado: es esperar a que llegue el tren.
>
> Abajo, el tiempo total desde que entras a la estación hasta que sale tu tren: 30,6 minutos si recargas, 20,5 si no, y 3 minutos en el Nos.
>
> Como control, la ley de Little se cumple: en la boletería, L igual a λ por W da 9.

**Si el profe pregunta (responde Renato):**

- **¿Qué significa que el andén tenga ρ = 0,29 si la gente espera 7,8 min?**  
  Que la espera del andén no la causa un servidor ocupado sino el horario del tren: el ρ del andén se mide solo mientras hay puertas abiertas (ocupado / disponible). Los pasajeros esperan a que llegue el tren, no a una puerta. *Dato:* Wq andén R 7,8 ± 1,1 min, L ≈ 196 personas, ρ 0,29 (lámina 10).

- **¿Cómo comprobaron que los indicadores son coherentes entre sí?**  
  Con la ley de Little: en la boletería L = λ·W = 1,00 × 9,0 ≈ 9,0, igual al L medido en el tiempo. Además, el M/M/3 en CIW da los mismos ρ, W, Wq, L y Lq que Erlang C, con errores de 1 % o menos (lámina 8).

---

## Lámina 11 · El cuello de botella es el itinerario

**Expone: Renato** · ≈ 1,5 min

**Renato dice:**

> Este es el hallazgo principal del trabajo. El gráfico muestra cuántos pasajeros quieren subir a cada tren a Rancagua, contra su capacidad de 717.
>
> Entre las 19:00 y las 19:40 no sale ningún tren, justo en la hora peak. Entonces el tren de las 19:40 recibe a 1.205 pasajeros que quieren subir y solo caben 717: quedan unos 488 abajo, en todas las réplicas, o sea todos los días.
>
> Esos pasajeros llenan el tren siguiente, que a su vez deja gente para el de después. En total, cerca de 1.000 pasajeros, el 22 %, no suben al primer tren que querían tomar.
>
> El Tren Nos, en cambio, va holgado: ningún tren pasa de 320 pasajeros.
>
> La conclusión es que el cuello de botella no está dentro de la estación, sino en el itinerario.

**Si el profe pregunta (responde Renato):**

- **¿Por qué dicen que el cuello de botella es el itinerario y no la boletería?**  
  Porque el componente que falla primero en la prueba de carga es el tren a Rancagua, ya con el 62 % de la demanda actual; la boletería falla recién con la demanda actual (×1,0). Y la boletería solo la usa el 4 % de los pasajeros, mientras el tren de 19:40 deja ≈ 488 personas abajo todos los días. *Dato:* ≈ 1.000 pasajeros (22 %) no suben a su primer tren (láminas 11 y 12).

- **¿Por qué el tren de 19:40 se llena tanto?**  
  Porque entre 19:00 y 19:40 no sale ningún tren, justo en la hora peak (18:30–19:30), y llegan ≈ 32 pasajeros por minuto. Durante 40 minutos se acumula la demanda de un tren y medio. *Dato:* 1.205 quieren subir para 717 lugares, en el 100 % de las réplicas (lámina 11).

---

## Lámina 12 · Pruebas de carga: límites máximos

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> El enunciado pide pruebas de carga para encontrar límites máximos. Multiplicamos toda la demanda, de la mitad al doble, con 10 réplicas por punto.
>
> Primero definimos cuándo un componente satura, y está en la tabla: la boletería si la espera pasa de 10 minutos o la fila de 20 personas, que es lo máximo observado; los torniquetes si la espera pasa de medio minuto o la utilización de 0,95; y los trenes si queda abajo el 1 % de los pasajeros o más.
>
> El resultado: lo primero que falla es el tren a Rancagua, y falla ya con el 62 % de la demanda actual, unos 15,5 pasajeros por minuto. O sea, hoy ya está saturado.
>
> La boletería llega a su límite justo en la demanda actual: con 10 % más, la espera sube a 13 minutos.
>
> Torniquetes y Tren Nos aguantan más del doble de la demanda.

**Si el profe pregunta (responde Sebastián):**

- **¿Qué criterio usaron para decir que algo está saturado?**  
  Boletería: Wq > 10 min o fila > 20 personas, porque 10 min es el intervalo típico entre trenes y 20 es la fila más larga observada. Torniquetes: Wq > 0,5 min o ρ peak ≥ 0,95. Trenes: ≥ 1 % de los pasajeros queda abajo, porque dejar gente en el andén es una falla de servicio aunque sea poca. *Dato:* lámina 12.

---

## Lámina 13 · Mejoras propuestas y re-simuladas

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> Con el diagnóstico propusimos mejoras concretas, operativas y con su costo. E1 abre las 4 boleterías en punta. E2 fomenta pagar con tarjeta bancaria directo en el torniquete, para que menos gente pase por la boletería. E3 agrega una salida a Rancagua a las 19:20, justo en el hueco de 40 minutos. E4 y E5 combinan. Y E6 agrega capacidad para cuando la demanda crezca: E6a con unidades dobles en tres salidas, E6b con tres salidas más.
>
> Re-simulamos cada escenario con 30 réplicas, con la demanda de hoy y con 20 % más, porque la demanda a Rancagua viene creciendo cerca de 7 % al año.
>
> Al arreglar un cuello aparecen otros: con E4 y 20 % más de demanda se llenan las salidas de 18:00, 19:20 y 20:15. E6 está diseñado justamente para eso.

**Si el profe pregunta (responde Sebastián):**

- **¿Por qué evaluaron con 20 % más de demanda?**  
  Porque Rancagua pasó de 29.070 pax/día (jul-2025) a 30.670 (abr-2026), ≈ +7,4 % al año: a ese ritmo, +20 % llega en unos 2,5 años. E4 empieza a dejar gente abajo sobre ×1,1 (en algo más de un año).

---

## Lámina 14 · Antes y después

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> Esta es la comparación cuantitativa antes y después. Mostramos la situación actual, E1, E3, E4 y las dos variantes de E6; E2 y E5 quedan muy parecidos a E1 y E4 y están en el README.
>
> Con la demanda actual: abrir las 4 boleterías baja la espera en boletería de 7,2 minutos a 0,13, pero no cambia nada para el 95 % que no recarga. La salida de las 19:20 es la que mueve todo: el tiempo total medio baja de 21 a 12 minutos y los que quedan abajo bajan de 1.001 a 9.
>
> E4, que combina ambas, deja el tiempo en 11,6 minutos, 13,3 para quien recarga, y solo 5 pasajeros abajo. Su límite sube de 0,62 a 1,10 veces la demanda actual.
>
> Con 20 % más de demanda, E4 vuelve a dejar unos 270 abajo y tres trenes sobre capacidad. E6a y E6b dejan cero.

*Sin preguntas previstas para esta lámina.*

---

## Lámina 15 · Economía: ¿se paga la mejora?

**Expone: Renato** · ≈ 1,5 min

**Renato dice:**

> El enunciado pide que el negocio sea factible: que los ingresos paguen sueldos y operación y dejen margen. Evaluamos el día hábil completo del servicio a Rancagua: 56 viajes de 82 kilómetros.
>
> Con 30.000 pasajeros y una tarifa efectiva de 2.205 pesos, que sale de mezclar tramos, horarios y tipos de pasajero, los ingresos son 66 millones por día. Los costos incluyen trenes, boleteros, el resto del personal, equipos y comisión bancaria. El margen hoy es 31,9 %.
>
> Para elegir usamos el costo total: operación más el costo del tiempo de espera, con un valor del tiempo de 3.000 pesos la hora. E4 cuesta 1,5 millones más al día en operación, pero ahorra 2,1 millones en espera: en total ahorra 0,59 millones diarios, unos 148 millones al año, y el margen sigue en 29,6 %.
>
> E6a cuesta 3,5 millones más al día que E4: no se paga con tiempo, se justifica porque nadie queda abajo.
>
> Y el margen resiste: solo se anula si el tren-km cuesta más de 13.100 pesos; supusimos 9.000.

**Si el profe pregunta (responde Renato):**

- **¿Los ingresos alcanzan para pagar sueldos y operación?**  
  Sí: con 30.000 pasajeros y una tarifa efectiva de $2.205, los ingresos son $66,15 M por día hábil, contra $45,03 M de operación (trenes, boleteros, otro personal, equipos y comisión bancaria). El margen es 31,9 % hoy y 29,6 % con E4. *Dato:* lámina 15, `economia_escenarios.csv`.

- **¿De dónde sale la tarifa efectiva de $2.205?**  
  Es lo que paga en promedio un pasajero, porque no todos pagan $3.300: muchos se bajan antes de Rancagua, viajan en horario bajo o tienen tarifa de estudiante o adulto mayor. Se promedian las tarifas de la app EFE con una mezcla supuesta: 67 % general, 20 % estudiante, 8 % adulto mayor y 5 % discapacidad; 65 % en horario alto. Eso da $1.141 por pasajero en el tramo San Bernardo, $1.724 en Buin Zoo–Hospital y $2.757 en Mostazal–Rancagua; ponderado por destino (15 %, 30 % y 55 %) da **$2.205**. Si se usara $3.300 para todos, los ingresos quedarían inflados en cerca de un 50 %. Está en `src/parametros.py` (`tarifa_efectiva_rancagua`).

- **¿La salida de las 19:20 se paga?**  
  Sí, en costo total: E4 cuesta $1,51 M/día más de operación y ahorra $2,11 M/día en tiempo de espera, así que el costo total baja $0,59 M/día (≈ $148 M al año). Con 20 % más de demanda el ahorro sube a $2,31 M/día. *Dato:* lámina 15.

- **¿Qué pasa si el costo por tren-km es mayor que $9.000?**  
  El margen sigue positivo hasta $13.600/tren-km en la situación actual y $13.100 con E4; hay una holgura de ≈ 45 %. *Dato:* panel derecho de `08_economia.png` (lámina 15).

- **¿EFE no recibe subsidio? ¿Tiene sentido hablar de margen?**  
  Evaluamos el margen operativo del servicio a Rancagua, no la empresa completa; es lo que pide el enunciado (que los ingresos cubran sueldos y operación). EFE recibe transferencias del Estado, y eso está declarado en las limitaciones del README.

---

## Lámina 16 · ¿Dependen las conclusiones de los supuestos?

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> Varios parámetros son supuestos nuestros, así que comprobamos si las conclusiones dependen de ellos. Movimos un supuesto a la vez, dos niveles cada uno, y re-simulamos seis escenarios con las dos demandas. El gráfico es un tornado: la línea oscura es el valor con los supuestos actuales y las barras muestran cuánto se mueve.
>
> Lo que no cambia con ningún supuesto: el cuello de botella sigue siendo el tren a Rancagua, y con 20 % más de demanda la recomendación sigue siendo E6a.
>
> Lo que sí importa: el perfil de la demanda, que mueve el límite del tren; la fracción que recarga, porque si fuera 3 % ya no hacen falta los boleteros extra y gana E3, que igual tiene la salida de 19:20; y el valor del tiempo: E4 conviene mientras valga al menos 2.170 pesos la hora.
>
> Lo que no importa: tiempos de validación, torniquetes del Nos, puertas y tarjeta bancaria.
>
> Por eso el dato que más conviene medir en terreno es cuántos pasajeros llegan por media hora.

**Si el profe pregunta (responde Sebastián):**

- **¿Las conclusiones dependen de los supuestos?**  
  Movimos cada supuesto [S] a la vez, dos niveles cada uno, y re-simulamos. El cuello de botella (el tren a Rancagua) y E6a con ×1,2 no cambian con ninguno. Importan tres: el perfil de demanda (el límite del tren hoy va de 0,52 a 0,67), *f* (con 3 % gana E3, que igual tiene la salida de 19:20) y el valor del tiempo. *Dato:* lámina 16.

- **¿Y si el valor del tiempo es menor que $3.000/h?**  
  E4 sigue siendo el más barato desde $2.170/h; el valor tendría que bajar un 28 % para que cambie. Entre $1.720 y $2.170/h gana E1 (abrir las 4 boleterías) y bajo $1.720/h, no hacer nada. Aun así, la salida de 19:20 se justifica por capacidad: sin ella ≈ 1.000 personas quedan abajo cada día.

- **En el CSV de sensibilidad, con $2.000/h gana "Base", pero ustedes dicen E1. ¿Cuál es?**  
  E1. La re-simulación de la sensibilidad deja fuera E1 y E2 porque no tocan el itinerario; entre los 6 escenarios re-simulados gana la situación actual. Pero el costo de E1 se calcula igual con los resultados de la sección 7.5, y con $2.000/h es el más barato. Está explicado en la nota ¹ de la sección 7.6 del README.

- **¿Qué dato les gustaría medir para mejorar el modelo?**  
  El perfil de la demanda: cuántos pasajeros llegan por media hora. Es el supuesto que más mueve el límite del tren y decide si E4 alcanza con la demanda actual (con otro perfil, E4 deja abajo entre 1,6 % y 3,3 %).

---

## Lámina 17 · Evidencia de cumplimiento

**Expone: Renato** · ≈ 1 min

**Renato dice:**

> Para cerrar la parte técnica, esta lámina resume la evidencia de que cumplimos cada requisito del enunciado y de la rúbrica, y en qué lámina se demuestra.
>
> El problema es real y acotado, con datos públicos, de la app de EFE y observados. Hay colas en serie y colas con 3 o más servidores. Mostramos que no se resuelve con fórmulas. Justificamos λ, μ, T y s, calibramos lo que no se puede observar y validamos CIW contra Erlang C. Obtuvimos e interpretamos W, L, Wq, Lq y ρ, hicimos pruebas de carga hasta encontrar los límites, propusimos mejoras, las re-simulamos y las comparamos, con su evaluación económica, y pusimos a prueba los supuestos.
>
> Todo está en el repositorio de GitHub, que se reproduce con un solo comando, junto con el registro de prompts del trabajo con el agente.

**Si el profe pregunta (responde Renato):**

- **¿Qué evidencia tienen de que cumplen cada requisito?**  
  La lámina 17 cruza cada requisito del enunciado y de la rúbrica con la lámina donde se demuestra, y el README tiene la misma tabla con los archivos del repositorio ("Dónde se cumple cada requisito").

- **¿Cómo usaron el agente de codificación?**  
  Con prompts de trabajo preparados, cada uno con una lista ordenada de instrucciones para una etapa: plan, código CIW, pruebas de carga y mejoras, ajustes, sensibilidad, limpieza del repositorio y presentación. Cada prompt está registrado con lo que hizo el agente, los errores encontrados y las decisiones (`prompts/registro-prompts.md`).

- **¿Se puede reproducir todo?**  
  Sí: `pip install -r requirements.txt` y `python src/ejecutar_todo.py` regeneran todos los CSV y gráficos con semillas fijas (≈ 7–9 min); dos corridas dan exactamente los mismos números. La sensibilidad es opcional (`SIM_SENSIBILIDAD=1`, ≈ 25 min) porque exige mucha CPU.

---

## Lámina 18 · Conclusiones y recomendación

**Expone: Sebastián** · ≈ 1,5 min

**Sebastián dice:**

> Las conclusiones. Primero: el cuello de botella del sistema es el itinerario, no la estación. El hueco de 40 minutos en la hora peak deja a unas 1.000 personas sin subir a su primer tren.
>
> Recomendación para hoy: E4, abrir las 4 boleterías en punta y agregar una salida a las 19:20. Baja el tiempo medio a Rancagua de 21 a 11,6 minutos, deja solo 5 pasajeros abajo, y es el escenario de menor costo total: ahorra 0,59 millones al día con un margen de 29,6 %.
>
> Cuando la demanda crezca un 20 %, en unos dos años y medio al ritmo actual, recomendamos E6a: correr con unidad doble las salidas de 18:00, 19:20 y 20:15. Con eso nadie queda abajo y el límite sube a 1,39 veces la demanda actual. Cuesta 3,5 millones más al día: es una decisión de nivel de servicio.
>
> Las conclusiones resisten los supuestos; lo que más conviene medir es la llegada de pasajeros por media hora.
>
> Todo el código, los resultados y el registro de prompts están en el repositorio. Quedamos atentos a sus preguntas.

**Si el profe pregunta (responde Sebastián):**

- **Si E6a cuesta más que E4, ¿por qué lo recomiendan?**  
  Porque con 20 % más de demanda E4 deja ≈ 270 pasajeros abajo cada día y E6a deja cero. E6a cuesta $3,54 M/día más: el tiempo ahorrado no lo paga, así que es una decisión de nivel de servicio, no de costo. Lo decimos así en la recomendación (lámina 18).

- **¿Por qué E6a y no E6b?**  
  Las dos dejan cero pasajeros abajo con ×1,2 y tienen el mismo costo total ($53,25 y $53,24 M/día). E6a cuesta $0,88 M/día menos de operación y no necesita surcos nuevos en la vía (usa las mismas salidas con unidad doble); E6b baja más el tiempo (8,3 vs 11,6 min) pero exige tres salidas más con solo 2 vías en Alameda.

- **¿Qué no modela el trabajo?**  
  No modela atrasos ni cancelaciones de salida, el abandono de la fila de boletería, ni que algunos pasajeros se vayan en otro medio al ver el tren lleno. La demanda por bloque y la mezcla de tarifas son supuestos construidos desde cifras diarias públicas, porque no hay conteos por hora (README, sección 9).
