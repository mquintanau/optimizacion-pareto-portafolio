# Proyecto Final: Optimización multiobjetivo (U8), dominancia y frontera de Pareto

**Tema:** Frontera de Pareto riesgo–retorno para un portafolio de acciones con
restricción de cardinalidad. Se comparan la ε-restricción exacta (MIQP), la suma
ponderada y NSGA-II.

**Datos:** Kaggle, *S&P 500 stock data* (`camnugent/sandp500`), con precios
diarios de 505 acciones entre feb-2013 y feb-2018.

**Entrega:** lunes 14 dic, 11:59 p.m. (artículo, código y presentación).
**Exposición:** martes 15 o jueves 17 dic (15 min + 5 de preguntas, hablan todos).

---

## 1. Planteamiento

### Problema real
Un gestor de inversiones reparte un capital entre acciones del S&P 500. Quiere
**máximo retorno esperado** y **mínimo riesgo** (varianza), y esos objetivos
chocan. En la práctica no compra 30 acciones: por costos de transacción y de
seguimiento se limita a **K acciones** (cardinalidad), cada una con un peso
entre `l` y `u`.

- **Quién decide:** el gestor.
- **Qué decide:** qué acciones comprar (`z_i` binaria) y cuánto de cada una (`x_i`).
- **Con qué datos:** retornos históricos 2013–2017 (μ y Σ) de Kaggle.

### Por qué es buen tema para la U8
- Hay dos objetivos en conflicto claros, con frontera de Pareto, ideal, nadir y rodilla.
- **La cardinalidad vuelve la frontera no convexa y con saltos.** Pasa lo mismo
  que con el plan I de la clase: la suma ponderada se salta puntos y la
  ε-restricción sí los encuentra. Ya lo comprobamos con los datos: **10 de 50
  puntos de la frontera exacta no son soportados**.
- Usa varias unidades del curso:
  - **U6:** variables binarias y Branch & Bound (el MIQP).
  - **U7:** KKT y multiplicadores. El multiplicador λ de la restricción ε es la tasa de intercambio riesgo/retorno.
  - **U8:** NSGA-II, dominancia y Pareto.
  - **U4:** la idea de precio sombra.

### Pregunta del artículo
¿Cuánta frontera pierde cada método (suma ponderada, NSGA-II) frente a la
frontera exacta, y a qué costo de cómputo, cuando la cardinalidad vuelve la
frontera no convexa? ¿Cómo cambia la decisión al mover K y u?

### Modelo (completo en `articulo/secciones/03_formulacion.tex`)
```
min  x'Σx                      (riesgo)
max  μ'x                       (retorno)
s.a. Σ x_i = 1
     l z_i ≤ x_i ≤ u z_i
     Σ z_i ≤ K,  z_i ∈ {0,1}
```
Instancia base: N = 30 acciones más líquidas, K = 5, l = 5 %, u = 40 %.
Para medir escala: N = 60 y N = 100.

### Métodos a comparar (la guía pide al menos dos)
| # | Método | Tipo | Responsable |
|---|---|---|---|
| 1 | ε-restricción + MIQP (SCIP) | exacto | Integrante 1 ✅ |
| 2 | Suma ponderada + MIQP (SCIP) | exacto, pero no ve la parte no convexa | Integrante 1 ✅ |
| 3 | NSGA-II (pymoo) con reparación de cardinalidad | metaheurística | Integrante 2 |

### Sensibilidad (la guía pide al menos dos parámetros)
1. **K** (cardinalidad): 2, 3, 4, 5, 8, 10, 30.
2. **u** (peso máximo): 0,25, 0,40, 0,60, 1,00.
3. Extra: evaluación **fuera de muestra** (feb-2017 a feb-2018).

---

## 2. Reparto de tareas

### Integrante 1: Manuel Quintana (coordinación, datos, modelo, método exacto) ✅ HECHO
- [x] Elegir tema y dataset, y armar la estructura del repositorio.
- [x] Descargar y limpiar los datos. Calcular μ y Σ para N = 30, 60 y 100 (`scripts/01_preparar_datos.py`).
- [x] Clase `Instancia` y evaluación de objetivos y factibilidad (`src/pareto_portafolio/modelo.py`).
- [x] Herramientas de Pareto para todos: dominancia, frontera, ideal, nadir, rodilla, puntos soportados, hipervolumen e IGD (`pareto.py`).
- [x] ε-restricción y suma ponderada exactas con SCIP, con el multiplicador λ por KKT (`exacto.py`, `scripts/02_frontera_exacta.py`).
- [x] Pruebas automáticas: 11 pruebas, con el ejemplo de clase A–I y comparación con fuerza bruta (`tests/`).
- [x] Artículo: plantilla IEEE (`articulo/main.tex`), sección **Formulación** completa, **Datos** y **Método exacto** escritos, resultado preliminar de la frontera exacta con figura.
- [x] Lista semilla de 18 referencias con DOI comprobado en Crossref (`articulo/referencias.bib`).
- [ ] Lunes: integrar los aportes de todos, compilar el PDF final y revisar formato IEEE (6–8 páginas).
- [ ] Exposición: problema y modelo (~4 min).

### Integrante 2: NSGA-II y comparación de métodos
Archivos: `src/pareto_portafolio/nsga2.py`, `scripts/03_nsga2.py`, `scripts/04_comparacion.py`
- [ ] Implementar `resolver_nsga2(inst, tam_poblacion, generaciones, semilla)` con pymoo.
  Usar codificación real y un **operador de reparación** que deje como máximo K activos y respete l ≤ x ≤ u con Σx = 1.
  Las instrucciones están en el docstring de `nsga2.py`. Validar con `modelo.es_factible`.
- [ ] Correr 10 semillas en N = 30, 60 y 100 (K = 5).
- [ ] Tabla comparativa: puntos no dominados, hipervolumen, IGD frente a la ε-restricción, tiempo total, tiempo por punto y brecha.
  Normalizar con el mismo ideal y nadir. Las funciones están en `pareto.py`.
- [ ] Figuras: las tres fronteras superpuestas (N = 30) y tiempo frente a N. Usar `graficas.py` para que el estilo sea igual en todas.
- [ ] Artículo: subsecciones IV-E (NSGA-II), IV-F (métricas) y V-B (comparación).
- [ ] Exposición: comparación de métodos (~4 min).

### Integrante 3: literatura, introducción y discusión
Archivos: `literatura/matriz_literatura.md`, `articulo/referencias.bib`, secciones 01, 02 y 07
- [ ] **Leer** las referencias semilla y completar la matriz (Problema | Modelo | Método | Datos | Conclusión).
  Corregir el borrador donde no coincida con el artículo. Hacen falta mínimo 10, de ellas 6 o más con revisión por pares y 4 o más de 2016 en adelante.
- [ ] ⚠️ No citar nada que no se haya leído. Una referencia falsa o mal atribuida **anula el 20 %** del criterio de literatura.
- [ ] Escribir la Introducción y los Trabajos relacionados, agrupados por ideas y terminando en el vacío que tomamos.
- [ ] Escribir la Discusión: nuestros resultados frente a chang2000, das1997, anagnostopoulos2010 y kaucic2019 (con datos de Integrante 2 y 4).
- [ ] Pasar la matriz al anexo del artículo.
- [ ] Exposición: qué dice la literatura (~3 min).

### Integrante 4: sensibilidad, decisión, presentación
Archivos: `scripts/05_sensibilidad.py`, secciones 06 y 08, resumen, `presentacion/`
- [ ] Sensibilidad en K y u con `exacto.epsilon_restriccion`. Para cada caso: frontera, **rodilla y sus acciones**, λ en la rodilla y número de puntos no soportados.
  Explicar cómo cambia **la decisión** (qué acciones entran o salen), no solo el valor.
- [ ] Evaluación fuera de muestra (2017–2018) de los portafolios de la frontera: ¿la rodilla sigue siendo buena?
- [ ] Artículo: sección VI (Sensibilidad), VIII (Conclusiones) y Resumen (150–250 palabras, 4–6 palabras clave).
- [ ] Presentación de 15 min en `presentacion/`, con la estructura: problema → literatura → modelo → comparación → sensibilidad → conclusiones.
- [ ] Exposición: sensibilidad y conclusiones (~4 min).

> **Todos** deben poder responder sobre cualquier parte, porque la nota de exposición es individual.
> Antes del martes cada uno corre `python -m pytest -q tests` y `scripts/02_frontera_exacta.py` y lee la formulación.

---

## 3. Cronograma (quedan ~36 horas)

| Cuándo | Qué | Quién |
|---|---|---|
| Dom 13, mañana | Planteamiento, datos, método exacto, plantilla del artículo | I1 ✅ |
| Dom 13, tarde/noche | NSGA-II funcionando en N = 30 | I2 |
| Dom 13, tarde/noche | Matriz con ≥10 referencias leídas, borrador de secc. 1–2 | I3 |
| Dom 13, tarde/noche | Corridas de sensibilidad K y u | I4 |
| Lun 14, 12 m | Resultados de I2 e I4 en `resultados/` y `figuras/`, secciones en borrador | I2, I3, I4 |
| Lun 14, 6 p.m. | Discusión y conclusiones (con los resultados ya hechos) | I3, I4 |
| Lun 14, 9 p.m. | PDF final integrado y revisado (6–8 págs.) y presentación lista | I1 + I4 |
| Lun 14, 11:59 p.m. | **Entrega**: artículo, código y presentación | I1 |
| Mar 15 / Jue 17 | Exposición | Todos |

## 4. Reglas para no pisarse
- Cada quien edita **solo sus archivos y sus secciones** `.tex`. Lo que cambie en `src/` compartido (modelo, pareto, exacto) se avisa primero.
- Las figuras van a `figuras/` en PDF y PNG, siempre con `graficas.estilo()`. Los colores son fijos por método.
- Los resultados van a `resultados/` en CSV, con nombres `{tipo}_N{n}_K{K}.csv`.
- Los objetivos se tratan siempre como **minimización**: `F = (riesgo, -retorno)`.

## 5. Chequeo contra la rúbrica
| Criterio | Peso | Dónde se cubre | Estado |
|---|---|---|---|
| Literatura (fuentes, matriz, síntesis) | 20 % | matriz + secc. 2 y 7 | 18 candidatas verificadas; falta leerlas (I3) |
| Problema y formulación | 15 % | secc. 3 | ✅ |
| Implementación y comparación | 20 % | secc. 4–5 | exacto ✅, NSGA-II y tabla pendientes (I2) |
| Sensibilidad | 10 % | secc. 6 | pendiente (I4) |
| Discusión y conclusiones propias | 15 % | secc. 7–8 | pendiente (I3, I4) |
| Escritura, IEEE, citación | 5 % | `articulo/` | plantilla ✅ |
| Exposición individual | 15 % | `presentacion/` | pendiente (todos) |
