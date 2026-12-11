# app.py
# API REST del CRUD de DataMart, adaptada al pipeline del examen.
# Expone los resultados del job MapReduce (ticket promedio por tienda)
# y conserva los endpoints de escritura del CRUD original.
# La base de datos se toma de DATABASE_URL (PostgreSQL en Compose,
# SQLite local si no se define, para pruebas en la laptop).
import os
from flask import Flask, jsonify, request
from sqlalchemy import create_engine, Column, String, Float, Integer
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///resultados.db")

engine = create_engine(DATABASE_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine, expire_on_commit=False)


class Resultado(Base):
    __tablename__ = "resultados"
    tienda = Column(String, primary_key=True)
    ticket_promedio = Column(Float, nullable=False)
    registros = Column(Integer, nullable=False)

    def a_dict(self):
        return {
            "tienda": self.tienda,
            "ticket_promedio": self.ticket_promedio,
            "registros": self.registros,
        }


Base.metadata.create_all(engine)

app = Flask(__name__)


@app.route("/")
def inicio():
    return jsonify({
        "api": "DataMart - resultados MapReduce",
        "endpoints": [
            "GET /resultados",
            "GET /resultados/<tienda>",
            "POST /resultados",
            "PUT /resultados/<tienda>",
            "DELETE /resultados/<tienda>",
        ],
    })


@app.route("/resultados", methods=["GET"])
def listar():
    sesion = Session()
    filas = sesion.query(Resultado).order_by(Resultado.tienda).all()
    respuesta = [f.a_dict() for f in filas]
    sesion.close()
    return jsonify(respuesta)


@app.route("/resultados/<tienda>", methods=["GET"])
def uno(tienda):
    sesion = Session()
    fila = sesion.query(Resultado).get(tienda)
    if fila is None:
        sesion.close()
        return jsonify({"error": "tienda no encontrada"}), 404
    respuesta = fila.a_dict()
    sesion.close()
    return jsonify(respuesta)


@app.route("/resultados", methods=["POST"])
def crear():
    datos = request.get_json(force=True)
    sesion = Session()
    if sesion.query(Resultado).get(datos["tienda"]) is not None:
        sesion.close()
        return jsonify({"error": "la tienda ya existe, usa PUT"}), 409
    fila = Resultado(
        tienda=datos["tienda"],
        ticket_promedio=float(datos["ticket_promedio"]),
        registros=int(datos["registros"]),
    )
    sesion.add(fila)
    sesion.commit()
    respuesta = fila.a_dict()
    sesion.close()
    return jsonify(respuesta), 201


@app.route("/resultados/<tienda>", methods=["PUT"])
def actualizar(tienda):
    datos = request.get_json(force=True)
    sesion = Session()
    fila = sesion.query(Resultado).get(tienda)
    if fila is None:
        sesion.close()
        return jsonify({"error": "tienda no encontrada"}), 404
    if "ticket_promedio" in datos:
        fila.ticket_promedio = float(datos["ticket_promedio"])
    if "registros" in datos:
        fila.registros = int(datos["registros"])
    sesion.commit()
    respuesta = fila.a_dict()
    sesion.close()
    return jsonify(respuesta)


@app.route("/resultados/<tienda>", methods=["DELETE"])
def borrar(tienda):
    sesion = Session()
    fila = sesion.query(Resultado).get(tienda)
    if fila is None:
        sesion.close()
        return jsonify({"error": "tienda no encontrada"}), 404
    sesion.delete(fila)
    sesion.commit()
    sesion.close()
    return jsonify({"eliminada": tienda})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
