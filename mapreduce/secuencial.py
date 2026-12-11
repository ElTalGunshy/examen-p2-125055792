#!/usr/bin/env python3
# secuencial.py
# Resuelve la misma pregunta que el job MapReduce pero con un script
# secuencial en Python: ticket promedio (ingreso promedio por registro)
# por tienda. Lee el CSV linea por linea, sin cargarlo todo en memoria.
# Uso: python3 secuencial.py ventas_125055792.csv
# Salida: tienda \t ticket_promedio \t registros (igual que part-00000)
import sys
import csv
import time

def main():
    ruta = sys.argv[1] if len(sys.argv) > 1 else "ventas_125055792.csv"
    inicio = time.time()
    acumulado = {}
    with open(ruta, newline="") as f:
        reader = csv.reader(f)
        for fila in reader:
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
            suma, n = acumulado.get(tienda, (0.0, 0))
            acumulado[tienda] = (suma + cantidad * precio, n + 1)
    for tienda in sorted(acumulado):
        suma, n = acumulado[tienda]
        print(f"{tienda}\t{suma / n:.2f}\t{n}")
    sys.stderr.write(f"Tiempo secuencial: {time.time() - inicio:.2f} s\n")

if __name__ == "__main__":
    main()
