# Guion de la exposición (15 min + 5 de preguntas)

**Responsable de las diapositivas: Integrante 4.** Hablan los cuatro integrantes.

| Min | Bloque | Quién | Diapositivas | Figura o tabla |
|---|---|---|---|---|
| 0–2 | El problema: un gestor, 30 acciones, quiere comprar solo 5. Retorno contra riesgo | I1 | 2 | `figuras/activos_N30` |
| 2–5 | Qué dice la literatura: Markowitz → cardinalidad (Chang) → métodos (ε, suma ponderada, NSGA-II) y el vacío que tomamos | I3 | 2–3 | matriz resumida |
| 5–7 | Modelo: variables, objetivos, restricciones, por qué la frontera deja de ser convexa, λ como tasa de intercambio | I1 | 2 | ecuaciones (1)–(6) |
| 7–11 | Comparación: frontera exacta frente a suma ponderada (puntos no soportados) frente a NSGA-II. Hipervolumen, IGD y tiempos para N = 30, 60 y 100 | I2 | 3 | `figuras/frontera_exacta_N30_K5` y tabla |
| 11–14 | Sensibilidad: qué pasa con la decisión al mover K y u, y fuera de muestra | I4 | 2–3 | fronteras por K |
| 14–15 | Conclusiones: qué le diríamos al gestor | I4 | 1 | |

## Diapositivas, una por una

Cada diapositiva lleva una idea, una figura o tabla y pocas palabras. Las cifras salen de
`resultados/` y del artículo; si algo cambia en la integración, se actualiza aquí.

| # | Título | Contenido | Figura o tabla | Quién |
|---|---|---|---|---|
| 1 | Frontera de Pareto riesgo–retorno con cardinalidad | Título, nombres, curso | — | I1 |
| 2 | Un gestor, 30 acciones, solo puede comprar 5 | Retorno contra riesgo de cada acción: las que más rinden son las más volátiles | `figuras/activos_N30` | I1 |
| 3 | Por qué es difícil | Comprar a lo sumo K acciones: la frontera deja de ser convexa y tiene saltos | — | I1 |
| 4 | Qué dice la literatura | Markowitz → cardinalidad → ε, suma ponderada, NSGA-II | matriz resumida | I3 |
| 5 | El vacío que tomamos | Comparar los tres métodos contra una frontera exacta *con* cardinalidad, en datos reales | — | I3 |
| 6 | El modelo | Variables x, z; min riesgo, max retorno; presupuesto, cotas l–u, cardinalidad K | ecuaciones (1)–(6) | I1 |
| 7 | λ: la tasa de intercambio | Varianza extra por unidad de retorno; si baja de golpe, cambiaron las acciones | — | I1 |
| 8 | La frontera exacta | 50 puntos, 10 no soportados; la suma ponderada deja huecos | `figuras/frontera_exacta_N30_K5` | I2 |
| 9 | Tres métodos, misma curva… | NSGA-II ≈ 2 % más de varianza; suma ponderada hasta 21,6 % en los huecos | `figuras/brecha_riesgo_N30_K5` | I2 |
| 10 | …distinto costo | Tabla de HV, IGD y tiempo para N = 30, 60, 100 | tabla de comparación del artículo y `figuras/tiempo_vs_N_K5` | I2 |
| 11 | ¿Qué pasa si cambia K? | Menos acciones: más riesgo en la zona media y muchos más saltos | `figuras/sensibilidad_K_N30` + tabla de sensibilidad en K, resumida | I4 |
| 12 | ¿Y si cambia el peso máximo u? | u solo cambia el tramo de alto retorno; la rodilla se mueve por los extremos | `figuras/sensibilidad_u_N30` | I4 |
| 13 | ¿Funciona en el año siguiente? | El orden se conserva, el nivel no; la rodilla da 21,7 % en vez de 31,7 % | `figuras/fuera_muestra_N30_K5` | I4 |
| 14 | Qué le diríamos al gestor | Tres conclusiones y limitaciones | — | I4 |

## Lo que dice el Integrante 4 (min 11–15)

**Diapositiva 11, cardinalidad (≈ 1 min 15 s).**
"Movimos K de 2 a 30 con todo lo demás fijo. K = 2 ni siquiera es factible: con un tope
de 40 % por acción, dos acciones suman 80 %. Al bajar K pasan dos cosas. La frontera se
aleja de la de Markowitz en la zona media: para 25 % de retorno hay que aceptar 15 % de
volatilidad con K = 10, 15,7 % con K = 5 y 17,2 % con K = 3. Y la frontera se llena de
saltos: los puntos no soportados pasan de 3 con K = 30 a 10 con K = 5 y 29 con K = 3. O
sea, la suma ponderada falla más justo con los K que un gestor usaría. En la decisión,
la rodilla siempre tiene CMCSA, FB y NFLX; K decide qué se agrega: AGN con 4, MSFT con 5,
y DIS, AAPL y AMZN con 8. Desde K = 10 la rodilla usa solo 9 acciones: ahí la
cardinalidad ya no la restringe."

**Diapositiva 12, peso máximo (≈ 1 min).**
"Con u pasa algo distinto. En la zona baja y media las cuatro fronteras son casi la
misma curva: para 25 % de retorno todas piden entre 15,6 % y 15,8 % de volatilidad. u
solo cambia el extremo de alto retorno: con u = 1 el modelo pone todo en Netflix. Ojo
con la rodilla: se mueve de 27 % a 42 % de retorno, pero no porque cambien los
portafolios de la zona media, sino porque se aleja el extremo y la rodilla se mide contra
los extremos. Por eso recomendamos elegir con un nivel de retorno o de riesgo, no solo
con la rodilla."

**Diapositiva 13, fuera de muestra (≈ 1 min).**
"Probamos los 50 portafolios en el año que el modelo no vio, de febrero de 2017 a
febrero de 2018. El orden se mantiene: la correlación entre retorno estimado y real es
0,94, y la de volatilidad 0,99. Pero el nivel no: los 50 tuvieron menos volatilidad de
la estimada y 43 menos retorno. La rodilla prometía 31,7 % y dio 21,7 %, y quedó
dominada. La razón es una sola acción: AGN se estimaba en +29 % y dio −29 %. Aun así le
ganó a repartir en partes iguales entre las 30 (12,3 %), y 39 de los 50 portafolios
también."

**Diapositiva 14, conclusiones (≈ 45 s).**
"Tres cosas. Uno: con cardinalidad la frontera no es convexa, y solo la ε-restricción
exacta la muestra completa; en estos tamaños tarda minutos. NSGA-II sirve cuando N crece
y basta una aproximación con cerca de 2 % más de riesgo. Dos: K cambia la forma de la
frontera y qué acciones se compran; u solo cambia el extremo de alto retorno. Tres: la
frontera ordena bien los portafolios, pero el retorno estimado es optimista; con pocas
acciones, un error en una sola pesa mucho. Limitaciones: un solo periodo de estimación,
un solo año de prueba, sin costos de transacción."

## Preguntas probables sobre sensibilidad (Integrante 4)
- ¿Por qué λ = 0 en la rodilla de K = 3? Porque esa rodilla cae justo después de un salto: se pidió 34,6 % de retorno y el óptimo da 35,6 %. La restricción de retorno no está activa, y un multiplicador de una restricción inactiva vale 0.
- ¿Por qué con K = 30 todavía hay puntos no soportados? Porque el peso mínimo l = 5 % también es una restricción con binarias: una acción o no se compra o se compra con al menos 5 %.
- ¿Por qué se mueve tanto la rodilla con u? Porque se calcula con los dos extremos normalizados; si el extremo de máximo retorno se aleja, la rodilla se corre aunque la zona media no cambie.
- ¿El modelo sirve si fuera de muestra rinde 10 puntos menos? Sirve para ordenar: la correlación es 0,94. No sirve para prometer un retorno exacto, porque μ estimado con datos históricos es el dato más incierto.
- ¿K = 3 le ganó a K = 5 fuera de muestra? Sí (30 % contra 21,7 %), pero por tener 60 % en FB y NFLX en un buen año para ambas. Con un solo año eso no se puede generalizar; lo que sí se repite es que más acciones dan menos volatilidad real.

## Preguntas probables, que todos deben poder responder
- ¿Por qué la suma ponderada no encuentra algunos puntos? Porque una recta solo toca la envolvente convexa (ejemplo del plan I de la clase).
- ¿Qué significa λ? Es la varianza extra por cada unidad de retorno pedida, es decir, la pendiente de la frontera. Si baja de golpe, hubo un cambio de acciones (tramo no convexo).
- ¿Por qué SCIP y no Símplex? Porque el riesgo es cuadrático y hay binarias: es un MIQP que se resuelve con Branch & Bound.
- ¿Qué garantiza NSGA-II? Nada: es una aproximación. Por eso se mide contra la frontera exacta.
- ¿Cómo se eligió el universo? Las N acciones más líquidas con historia completa, con datos de 2013–2017 para estimar y 2017–2018 para probar.
