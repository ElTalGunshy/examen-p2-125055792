# Dockerfile del servicio hadoop
# Imagen base Debian con Java 17, Python 3 y Hadoop 3.4.1 en modo standalone,
# mas OpenSSH Server para el acceso sin contrasena (Parte B del examen).
FROM debian:bookworm-slim

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV HADOOP_HOME=/opt/hadoop
ENV PATH=$PATH:$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin
ENV HADOOP_VERSION=3.4.1

RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-17-jdk \
    python3 \
    openssh-server \
    openssh-client \
    wget \
    procps \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

# Descargar y descomprimir Hadoop
RUN wget -q https://dlcdn.apache.org/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz -O /tmp/hadoop.tar.gz \
    && tar -xzf /tmp/hadoop.tar.gz -C /opt \
    && mv /opt/hadoop-${HADOOP_VERSION} /opt/hadoop \
    && rm /tmp/hadoop.tar.gz

# Usuario hadoop y acceso SSH sin contrasena con llaves
RUN useradd -m -s /bin/bash hadoop \
    && mkdir -p /var/run/sshd /home/hadoop/.ssh \
    && ssh-keygen -t ed25519 -f /home/hadoop/.ssh/id_ed25519 -N "" \
    && cp /home/hadoop/.ssh/id_ed25519.pub /home/hadoop/.ssh/authorized_keys \
    && chown -R hadoop:hadoop /home/hadoop/.ssh /opt/hadoop \
    && chmod 700 /home/hadoop/.ssh \
    && chmod 600 /home/hadoop/.ssh/authorized_keys

# Carpetas de trabajo del pipeline
RUN mkdir -p /data/input /data/output \
    && chown -R hadoop:hadoop /data

USER root
WORKDIR /home/hadoop

# sshd corre como root (lo necesita para el puerto 22); el usuario hadoop
# entra con sus llaves y es el que ejecuta el job de MapReduce.
# El contenedor queda corriendo con sshd en primer plano.
CMD ["/usr/sbin/sshd", "-D"]
