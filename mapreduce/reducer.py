#!/usr/bin/env python3
# reducer.py
# Reducer de Hadoop Streaming para la pregunta de negocio:
# Ticket promedio (ingreso promedio por registro) por tienda.
# Recibe lineas ordenadas por tienda: tienda \t ingreso \t 1
# Emite: tienda \t ticket_promedio \t registros
import sys

tienda_actual = None
suma_ingreso = 0.0
conteo = 0

def emitir(tienda, suma, n):
    if tienda is not None and n > 0:
        print(f"{tienda}\t{suma / n:.2f}\t{n}")

for linea in sys.stdin:
    linea = linea.strip()
    if not linea:
        continue
    try:
        tienda, ingreso, uno = linea.split("\t")
        ingreso = float(ingreso)
        uno = int(uno)
    except ValueError:
        continue
    if tienda != tienda_actual:
        emitir(tienda_actual, suma_ingreso, conteo)
        tienda_actual = tienda
        suma_ingreso = 0.0
        conteo = 0
    suma_ingreso += ingreso
    conteo += uno

emitir(tienda_actual, suma_ingreso, conteo)
