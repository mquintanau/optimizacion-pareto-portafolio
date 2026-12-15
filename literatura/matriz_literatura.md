# Matriz de literatura

**Responsable: Integrante 3.**

> ⚠️ **Estado de la lectura.** Esta matriz la preparó Claude (IA) a partir del **texto** de cada
> fuente, no de memoria ni del borrador anterior. Eso **no** reemplaza la lectura del equipo: la
> columna "Leída por" se llena solo cuando una persona haya abierto el artículo y confirmado la fila.

Requisitos de la guía: mínimo 10 referencias, 6 o más con revisión por pares y 4 o más de 2016 en adelante.
Cuenta de las citadas en las secciones 1, 2 y 7 y en el anexo: **12 referencias, 10 con revisión por pares
(blank2020 es de software: sin ella son 9) y 5 de 2016 en adelante**.

## Referencias usadas

| Ref. | Problema | Modelo | Método | Datos | Conclusión | Rev. por pares | ≥2016 | Texto | Leída por |
|---|---|---|---|---|---|---|---|---|---|
| [bertsimas2009] | QP convexo con límite de variables no nulas: portafolios y selección de variables en regresión | Cuadrático con cardinalidad y compra mínima | Branch & Bound sin binarias; nodos con Lemke; heurística en la raíz | Aleatorios, hasta 500 activos | Ventajas sobre CPLEX, sobre todo con K pequeño frente al número de activos; probar optimalidad sigue siendo el cuello de botella | sí |  | [abrir](https://www.mit.edu/~dbertsim/papers/Optimization/Algorithm%20For%20Cardinality-Constrained%20Quadratic%20Optimization.pdf) | |
| [bertsimas2022] | Portafolio disperso a gran escala | Media-varianza con cardinalidad, compra mínima y término ridge | Aproximación externa (planos de corte), exacto | OR-Library, instancias de Frangioni y Gentile, S&P 500, Russell 1000, Wilshire 5000 | Certifica óptimos hasta 3200 acciones; la compra mínima y el retorno mínimo lo hacen más lento | sí | ✔ | [abrir](https://arxiv.org/abs/1811.00138) | |
| [blank2020] | Falta de software multiobjetivo completo en Python | No aplica | Biblioteca pymoo: algoritmos, operadores propios, reparación e indicadores | Problemas de prueba | Marco modular y extensible; incluye NSGA-II, IGD e hipervolumen | sí | ✔ | [abrir](https://arxiv.org/abs/2002.04504) | |
| [brito2014] | Cuántas acciones tener frente a media-varianza | Biobjetivo: cardinalidad y media-varianza (permite ventas en corto) | Búsqueda directa multiobjetivo sin derivadas | FTSE 100 y Fama/French | Muchos portafolios con pocas acciones superan fuera de muestra a los pesos iguales | sí |  | [abrir](https://www.mat.uc.pt/~lnv/papers/cardMV.pdf) | |
| [cesarone2011] | Portafolio con pocas acciones y cotas de peso | Media-varianza, MAD y CVaR con cardinalidad | Exacto por conjuntos crecientes (QP estándar); CPLEX para MAD y CVaR | OR-Library y cinco mercados nuevos; más de 2000 activos | Con cardinalidad la varianza mínima puede no ser convexa ni creciente; su método cuadrático es más rápido que CPLEX en los modelos lineales | no (preprint) |  | [abrir](https://arxiv.org/abs/1105.3594) | |
| [deb2002] | Optimización multiobjetivo general | No aplica | NSGA-II: orden no dominado, elitismo y distancia de crowding | Nueve problemas de prueba y otros con restricciones | Mejor dispersión y convergencia que PAES y SPEA en la mayoría, no en todos | sí |  | [abrir](https://zenodo.org/record/6487417) | |
| [ikhlef2023] | Portafolio con cardinalidad y pares de activos prohibidos | Biobjetivo riesgo-retorno con binarias | Colonia de hormigas para elegir activos; NSGA-II y NSGA-III para pesos | Hang Seng, S&P 100, S&P 500, NASDAQ | Gana al exacto en alto retorno; el exacto es mejor en bajo riesgo en mercados pequeños. Comparación solo gráfica | sí | ✔ | [abrir](https://www.scielo.br/j/pope/a/bBcNMr7kKbbSXCKTZM89fYC/?lang=en) | |
| [kaucic2019] | Portafolio con riesgo a la baja | Retorno con semivarianza, CVaR o ambos; sin cardinalidad | NSGA-II y SPEA2 con otros operadores; 20 corridas | Cinco mercados, 28 a 1203 activos | Sus variantes mejoran IGD e hipervolumen; las de la literatura fallan en universos grandes | sí | ✔ | [abrir](https://www.econstor.eu/handle/10419/237167) | |
| [kim2005] | Generar fronteras biobjetivo bien repartidas | Suma ponderada con restricciones adicionales | Suma ponderada adaptativa | Dos ejemplos numéricos y una armadura | La suma ponderada usual no llega a zonas no convexas ni reparte bien; la adaptativa sí | sí |  | [abrir](http://strategic.mit.edu/docs/2_6a_SMO_AWS_biobjective.pdf) | |
| [mavrotas2013] | Conjunto de Pareto exacto en programación entera | Programación entera multiobjetivo | ε-restricción aumentada (AUGMECON2) | Mochila multidimensional y set packing; caso de selección de proyectos | Encuentra el conjunto exacto y evita iteraciones redundantes | sí |  | [abrir](https://mpra.ub.uni-muenchen.de/105034/) | |
| [ramezani2026] | Portafolio con cardinalidad en mercados grandes (preprint) | Media-varianza con límites al número de activos | NSGA-II con representación, operador y reparación propios | DAX 100, S&P 100, Nikkei 225 y bolsa de Teherán | Supera al NSGA-II estándar, y la diferencia crece con el mercado; la referencia es la frontera sin cardinalidad | no (preprint) | ✔ | [abrir](https://arxiv.org/abs/2607.09566) | |
| [zitzler1999] | Comparar algoritmos evolutivos multiobjetivo | Mochila 0/1 multiobjetivo | SPEA; medidas de espacio cubierto y cobertura | Nueve instancias de mochila y otros dos problemas | SPEA supera a los otros cuatro; sugiere comparar también con métodos exactos | sí |  | [abrir](https://www.cse.unr.edu/~sushil/class/gas/papers/StrengthParetoEA.pdf) | |

Detalles que conviene saber para las preguntas:
- **bertsimas2022**: el texto consultado es la versión de arXiv, que no tiene sección titulada "Conclusión"; la fila sale del resumen y de "Summary of Findings".
- **cesarone2011** es el preprint de arXiv (mayo de 2011; antes figuraba como 2010 por error). Según arXiv, la versión publicada es *Computational Management Science* 12(3):345–370, 2015, doi:10.1007/s10287-014-0210-1, y así quedó anotado en `referencias.bib`. cesarone2013 es otro artículo de revista sobre el mismo método, pero no está en acceso abierto.
- **ikhlef2023** da dos cifras distintas para el número de activos del S&P 500 (276 y 476), por eso aquí no se cita ninguna.
- **kaucic2019** no impone cardinalidad ni usa la varianza. El borrador sugería citarlo como evidencia de que NSGA-II "se acerca a la frontera exacta": no lo dice. Su referencia es la unión de las soluciones de los algoritmos comparados.

## ⚠️ Citadas en las secciones 3 y 4, sin texto completo verificado

Están en lo que escribió Integrante 1. No hay copia abierta que se pudiera leer: hay que
abrirlas con el acceso de la universidad (SINAB) **antes de entregar**, o cambiar la cita.

| Ref. | Dónde se cita | Qué se le atribuye | Qué se pudo comprobar | Si no se consigue |
|---|---|---|---|---|
| markowitz1952 | secc. 3, dominancia | El modelo media-varianza | Nada del original | brito2014 describe el modelo |
| chang2000 | secc. 3, dominancia | Tramos no convexos y saltos con cardinalidad | Solo de segunda mano: ramezani2026 dice que Chang et al. mostraron que la frontera puede ser discontinua | cesarone2011 (secc. 2.1) para la no convexidad |
| haimes1971 | secc. 3, ε-restricción | El método de ε-restricción | Nada del original | mavrotas2013 |
| mavrotas2009 | secc. 4, método exacto | Evitar puntos débilmente dominados | El resumen lo confirma, en el repositorio de la NTUA | mavrotas2013 |
| das1997 | secc. 4, suma ponderada | Solo encuentra la envolvente convexa; pesos uniformes no dan puntos uniformes | Solo de segunda mano: kim2005 lo atribuye a ese artículo, entre otros | kim2005 |

Las que usa Integrante 2 en la sección 4 (deb2002, blank2020 y zitzler1999) sí están en la matriz.

## Candidatas no usadas

Siguen en `referencias.bib`, pero como nadie las cita no salen en el PDF. No se citan porque no se
consiguió el texto completo: kalayci2019, anagnostopoulos2010, woodside2011, metaxiotis2012, cesarone2013,
ertenlice2018 y kolm2014. De woodside2011, cesarone2013 y kolm2014 solo se vio el resumen.
