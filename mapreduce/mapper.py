#!/usr/bin/env python3
# mapper.py
# Mapper de Hadoop Streaming para la pregunta de negocio:
# Ticket promedio (ingreso promedio por registro) por tienda.
# Lee lineas CSV por stdin y emite: tienda \t ingreso \t 1
# Ignora el encabezado y las lineas mal formadas sin truncar el job.
import sys
import csv

reader = csv.reader(sys.stdin)
for fila in reader:
    # Encabezado: id,fecha_hora,tienda,categoria,producto,cantidad,precio_unitario,metodo_pago
    if not fila or fila[0] == "id":
        continue
    try:
        tienda = fila[2].strip()
        cantidad = int(fila[5])
        precio = float(fila[6])
    except (IndexError, ValueError):
        continue
    if not tienda:
        continue
    ingreso = cantidad * precio
    print(f"{tienda}\t{ingreso:.2f}\t1")
