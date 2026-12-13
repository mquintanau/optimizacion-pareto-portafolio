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

Preguntas probables, que todos deben poder responder:
- ¿Por qué la suma ponderada no encuentra algunos puntos? Porque una recta solo toca la envolvente convexa (ejemplo del plan I de la clase).
- ¿Qué significa λ? Es la varianza extra por cada unidad de retorno pedida, es decir, la pendiente de la frontera. Si baja de golpe, hubo un cambio de acciones (tramo no convexo).
- ¿Por qué SCIP y no Símplex? Porque el riesgo es cuadrático y hay binarias: es un MIQP que se resuelve con Branch & Bound.
- ¿Qué garantiza NSGA-II? Nada: es una aproximación. Por eso se mide contra la frontera exacta.
- ¿Cómo se eligió el universo? Las N acciones más líquidas con historia completa, con datos de 2013–2017 para estimar y 2017–2018 para probar.
