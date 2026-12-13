"""Paso 5 (RESPONSABLE: Integrante 4): análisis de sensibilidad.

La guía pide mover al menos dos parámetros y explicar cómo cambia la DECISIÓN
(qué activos se compran y con qué pesos), no solo el valor objetivo.

Parámetros propuestos (todos con exacto.epsilon_restriccion sobre N=30):
  1. Cardinalidad K en {2, 3, 4, 5, 8, 10, 30}: cómo se acerca la frontera a la
     de Markowitz y cuántos puntos no soportados aparecen (pareto.soportados).
  2. Peso máximo u en {0.25, 0.40, 0.60, 1.00}: concentración del portafolio
     de máximo retorno.
  3. (Opcional) peso mínimo l en {0, 0.05, 0.10}.
  4. Fuera de muestra: evaluar los portafolios de la frontera con
     d.retornos_prueba (2017-2018) y comparar retorno/volatilidad reales vs.
     estimados. ¿Sigue siendo buena la rodilla?
Para cada caso reportar: la rodilla (pareto.rodilla) y sus activos, el
multiplicador (columna "multiplicador" = d varianza / d retorno) en la rodilla,
y una figura de fronteras superpuestas.

Ejemplo mínimo:
    d = datos.cargar_procesados(30)
    for K in [2, 3, 5, 10]:
        inst = modelo.desde_datos(d, K=K, l=0.05, u=0.40)
        df = exacto.epsilon_restriccion(inst, 30)
"""
raise SystemExit("Pendiente (Integrante 4)")
