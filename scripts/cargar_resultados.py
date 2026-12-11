#!/usr/bin/env python3
# cargar_resultados.py
# Lee la salida del job MapReduce (part-00000) e inserta los registros
# en la tabla "resultados" de la base de datos.
# Uso: python3 scripts/cargar_resultados.py salida/part-00000
# La base de datos se toma de DATABASE_URL (PostgreSQL en Compose,
# SQLite local si no se define, para pruebas en la laptop).
import os
import sys
from sqlalchemy import create_engine, Column, String, Float, Integer
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///resultados.db")

engine = create_engine(DATABASE_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine)


class Resultado(Base):
    __tablename__ = "resultados"
    tienda = Column(String, primary_key=True)
    ticket_promedio = Column(Float, nullable=False)
    registros = Column(Integer, nullable=False)


def main():
    ruta = sys.argv[1] if len(sys.argv) > 1 else "salida/part-00000"
    Base.metadata.create_all(engine)
    sesion = Session()
    insertados = 0
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            tienda, ticket, registros = linea.split("\t")
            fila = Resultado(
                tienda=tienda,
                ticket_promedio=float(ticket),
                registros=int(registros),
            )
            sesion.merge(fila)
            insertados += 1
    sesion.commit()
    sesion.close()
    print(f"Insertados {insertados} registros en la tabla resultados")


if __name__ == "__main__":
    main()
