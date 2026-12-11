# Examen Segundo Parcial — Pipeline de datos contenerizado

Materia: Manejo Masivo de Datos (Big Data), Segundo Parcial, UPQ
Autor: David Alejandro Palacios Conejo, grupo IDIA 221
Matrícula: 125055792

## Pregunta asignada

El último dígito de mi matrícula es **2**, así que mi pregunta es:

**Ticket promedio (ingreso promedio por registro) por tienda.**

El ingreso de cada venta es `cantidad x precio_unitario`. El ticket promedio de una tienda es la suma de sus ingresos entre la cantidad de registros de esa tienda.

## Qué hay en este repositorio

- `generar_dataset.py`: genera `ventas_125055792.csv` con mi matrícula como semilla (5 millones de registros, unos 400 MB). El CSV no se sube al repositorio.
- `hadoop/Dockerfile`: imagen Debian con Java 17, Python 3, Hadoop 3.4.1 en modo standalone y OpenSSH Server con llaves sin contraseña.
- `docker-compose.yml`: tres servicios (hadoop, db con PostgreSQL y api con Flask) en una red, con volumen nombrado para la base de datos y variables en `.env`.
- `mapreduce/mapper.py` y `mapreduce/reducer.py`: job de Hadoop Streaming que responde la pregunta.
- `mapreduce/secuencial.py`: la misma pregunta resuelta con un script secuencial.
- `api/`: CRUD en Flask con los endpoints de resultados.
- `scripts/cargar_resultados.py`: lee `part-00000` e inserta los registros en la tabla `resultados`.

## Cómo reproducirlo

1. Generar el dataset (tarda unos minutos):
   `python3 generar_dataset.py 125055792`
   Mover el CSV a la carpeta del volumen: `mkdir -p datos && mv ventas_125055792.csv datos/`
2. Crear el archivo de variables: `cp .env.example .env`
3. Levantar todo con un solo comando:
   `docker compose up --build -d`
4. Comprobar el ambiente:
   `docker exec -u hadoop hadoop hadoop version`
   `docker exec -u hadoop hadoop ssh localhost "echo conexion sin contrasena"`
5. Correr el job MapReduce (como usuario hadoop):
   `docker exec -u hadoop hadoop hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar -input /data/input/ventas_125055792.csv -output /data/output/resultado -mapper mapper.py -reducer reducer.py -file mapreduce/mapper.py -file mapreduce/reducer.py`
   Nota: antes hay que copiar `mapper.py` y `reducer.py` al contenedor o montarlos; el comando `-file` los sube al job desde la ruta donde se ejecuta.
6. Ver el resultado: `cat salida/part-00000`
7. Resolver lo mismo en secuencial y comparar tiempos:
   `time python3 mapreduce/secuencial.py datos/ventas_125055792.csv > salida/secuencial.txt`
8. Cargar los resultados en la base de datos:
   `DATABASE_URL=postgresql://datamart:datamart@localhost:5432/datamart python3 scripts/cargar_resultados.py salida/part-00000`
9. Probar la API: `curl http://localhost:8000/resultados` y `curl http://localhost:8000/resultados/T001`
10. Comprobar persistencia: `docker compose down && docker compose up -d` y volver a pedir `GET /resultados`; los datos siguen ahí porque viven en el volumen nombrado `pgdata`.

## Tiempos medidos

Verificación local con una muestra de 20,000 registros (semilla 125055792), Hadoop 3.4.1 standalone, 2026-12-10 (ver `evidencias/verificacion_local.txt`):

- Tiempo del job MapReduce (Hadoop Streaming): 10.83 s
- Tiempo del script secuencial: 0.04 s
- Los dos resultados son idénticos (24 tiendas, mismo ticket promedio en cada una).

Pendiente de la corrida real en la laptop (dataset completo de 5 millones de registros). Se anotan aquí después de correr el paso 5 y el paso 7 con `time`:

- Tiempo del job MapReduce (Hadoop Streaming): pendiente
- Tiempo del script secuencial: pendiente

## Comparativa (Parte C2)

Pendiente de redactar con los tiempos reales de la corrida completa. La idea a comprobar: con un archivo de 400 MB en una sola máquina, el script secuencial puede ser más rápido que MapReduce porque el job paga el arranque de la JVM, la lectura por bloques y la fase de ordenado (shuffle), mientras el secuencial lee el archivo una sola vez en un solo proceso. MapReduce conviene cuando el volumen ya no cabe cómodo en una máquina o el trabajo se reparte en un clúster.

## Teoría (Parte E)

1. Hadoop tiene tres modos. En standalone todo corre en un solo proceso JVM en la máquina local, sin daemons y con el sistema de archivos local, sin HDFS. En pseudo-distribuido los daemons (NameNode, DataNode, ResourceManager, NodeManager) corren en una sola máquina y ya se usa HDFS. En totalmente distribuido esos daemons se reparten en varias máquinas de un clúster, también con HDFS. HDFS se usa en pseudo-distribuido y en totalmente distribuido, no en standalone.

2. El dataset se monta como volumen y no se copia con COPY por dos razones: primero, pesa unos 400 MB y es distinto por alumno (depende de la matrícula), así que copiarlo inflaría la imagen y obligaría a reconstruirla cada vez que se regenera; segundo, el CSV no debe quedar dentro de la imagen ni del repositorio, y con el volumen se puede regenerar o cambiar sin tocar la imagen.

3. Al ejecutar `docker compose down` los contenedores se detienen y se eliminan, pero los volúmenes nombrados no se borran, así que los datos de la base de datos siguen ahí al volver a levantar. Con `docker compose down -v` también se eliminan los volúmenes nombrados, así que los datos se pierden.

4. MapReduce no siempre es más rápido con 400 MB porque el job paga costos fijos: arrancar la JVM, repartir el trabajo, ordenar los pares intermedios y escribir la salida. Un script secuencial lee el archivo una sola vez en un solo proceso y no paga nada de eso. MapReduce conviene cuando el archivo ya no cabe en memoria, cuando el trabajo se puede partir en muchas tareas independientes o cuando se corre en un clúster con varios nodos.

5. CMD es el comando por defecto que corre el contenedor al arrancar y se puede cambiar al hacer `docker run` con otro comando; ENTRYPOINT es el ejecutable fijo del contenedor y lo que se le pase al arrancar se le agrega como argumento. COPY copia archivos del contexto de construcción al contenedor; ADD hace lo mismo pero además puede descargar de una URL y descomprimir archivos tar automáticamente.

## Defensa oral (Parte F)

Cambios que el docente puede pedir en vivo y dónde se hacen:

- Cambiar el puerto expuesto de la API: se cambia el `8000:8000` de `docker-compose.yml` (y el puerto en `api/app.py` si se quiere) y se vuelve a levantar con `docker compose up -d`.
- Modificar el mapper o el reducer para otra agregación: se edita `mapreduce/mapper.py` o `mapreduce/reducer.py` y se vuelve a correr el job del paso 5.
- Borrar el volumen de la base de datos y recargar: `docker compose down -v`, `docker compose up -d` y repetir el paso 8.
- Explicar el Dockerfile o el compose línea por línea: ver los comentarios de `hadoop/Dockerfile` y `docker-compose.yml`.
