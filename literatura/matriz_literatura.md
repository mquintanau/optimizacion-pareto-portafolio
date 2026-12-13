# Matriz de literatura

**Responsable: Integrante 3.**

Integrante 1 dejó esta lista semilla. Todos los DOI se comprobaron en Crossref el
13-dic-2026: existen, y título, autores, revista y páginas coinciden con `articulo/referencias.bib`.

> ⚠️ **Integridad académica.** Las columnas *Problema, Modelo, Método, Datos y Conclusión* son un
> **borrador** que hay que confirmar **leyendo cada artículo**. Si algo no coincide con lo que dice
> el artículo, se corrige o se borra. Cada referencia que entre al artículo debe estar leída y
> marcada ✅ en la columna "Leída por".

Requisitos de la guía:
- Mínimo 10 referencias.
- Al menos 6 artículos de revista o congreso con revisión por pares. Libros y software no cuentan dentro de esas 6.
- Al menos 4 de los últimos 10 años (2016 o después).

| Ref | Año | Revisada por pares | ≥2016 |
|---|---|---|---|
| markowitz1952 | 1952 | sí | |
| chang2000 | 2000 | sí | |
| deb2002 | 2002 | sí | |
| das1997 | 1997 | sí | |
| haimes1971 | 1971 | sí | |
| mavrotas2009 | 2009 | sí | |
| zitzler1999 | 1999 | sí | |
| kalayci2019 | 2019 | sí | ✔ |
| anagnostopoulos2010 | 2010 | sí | |
| bertsimas2009 | 2009 | sí | |
| woodside2011 | 2011 | sí | |
| metaxiotis2012 | 2012 | sí | |
| cesarone2013 | 2013 | sí | |
| blank2020 (pymoo, software) | 2020 | sí (IEEE Access) | ✔ |
| kaucic2019 | 2019 | sí | ✔ |
| ertenlice2018 | 2018 | sí | ✔ |
| bertsimas2022 | 2022 | sí | ✔ |
| kolm2014 | 2014 | sí | |

Cuenta: 18 candidatas, 5 de 2016 en adelante. Si alguna no sirve, buscar reemplazo en Scopus con
`cardinality constrained portfolio NSGA-II`, `epsilon-constraint mixed integer portfolio` y
`multi-objective portfolio Pareto front exact`. Hacer búsqueda hacia atrás desde kalayci2019 y
metaxiotis2012.

## Matriz (columnas exigidas en la guía)

| Ref. | Problema | Modelo | Método | Datos | Conclusión | Leída por |
|---|---|---|---|---|---|---|
| [markowitz1952] | Selección de portafolio | Media-varianza | Analítico/geométrico | Ilustrativos | Diversificar reduce riesgo; hay un conjunto de portafolios eficientes | |
| [chang2000] | Portafolio con cardinalidad y cotas | Media-varianza + K activos + cotas (MIQP) | GA, búsqueda tabú, recocido simulado | OR-Library (Hang Seng, DAX, FTSE, S&P, Nikkei) | Con cardinalidad la frontera puede ser discontinua; las heurísticas la aproximan | |
| [deb2002] | Optimización multiobjetivo general | — | NSGA-II (orden no dominado + distancia de crowding) | Problemas de prueba ZDT y otros | Más rápido y con mejor dispersión que NSGA, PAES y SPEA | |
| [das1997] | Generación de fronteras de Pareto | Suma ponderada | Análisis geométrico | Ejemplos | La suma ponderada no encuentra puntos en zonas no convexas y reparte mal los puntos | |
| [haimes1971] | Problema bicriterio | ε-restricción | — | — | (completar al leer) | |
| [mavrotas2009] | Programación matemática multiobjetivo | ε-restricción aumentada (AUGMECON) | Exacto (MILP) | Instancias de prueba | Evita soluciones débilmente eficientes y acelera la ε-restricción | |
| [zitzler1999] | Comparación de MOEA | — | SPEA; métrica de hipervolumen | Mochila multiobjetivo | (completar al leer) | |
| [kalayci2019] | Revisión de modelos media-varianza | Media-varianza y extensiones | Revisión (exactos y heurísticos) | — | (completar al leer) | |
| [anagnostopoulos2010] | Portafolio con 3 objetivos y variables discretas | Riesgo, retorno, número de activos | MOEA y ε-restricción exacta | (completar) | (completar al leer) | |
| [bertsimas2009] | QP con cardinalidad | MIQP | Branch-and-bound especializado | (completar) | (completar al leer) | |
| [woodside2011] | Frontera eficiente con cardinalidad | MIQP | Heurísticas (GA, tabú, SA) con subproblemas QP | OR-Library + más grandes | (completar al leer) | |
| [metaxiotis2012] | Revisión MOEA en portafolios | Varios | Revisión | — | (completar al leer) | |
| [cesarone2013] | Media-varianza con cardinalidad | MIQP | Increasing Set Algorithm (exacto/heurístico) | OR-Library + otros | (completar al leer) | |
| [blank2020] | Software | — | pymoo (NSGA-II, etc.) | — | Biblioteca que usamos | |
| [kaucic2019] | Portafolio con medidas de riesgo | Varias medidas de riesgo | NSGA-II y SPEA2 mejorados | (completar) | (completar al leer) | |
| [ertenlice2018] | Revisión de inteligencia de enjambre en portafolios | Varios | Revisión | — | (completar al leer) | |
| [bertsimas2022] | Selección dispersa de portafolios | MIQP con cardinalidad | Exacto escalable (planos de corte) | (completar) | (completar al leer) | |
| [kolm2014] | Retos prácticos de optimización de portafolios | Varios | Revisión | — | (completar al leer) | |
