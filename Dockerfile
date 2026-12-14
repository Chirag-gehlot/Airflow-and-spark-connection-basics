
FROM astrocrpublic.azurecr.io/runtime:3.4-1

USER root

# Install Java 21 and utilities
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    openjdk-21-jre-headless \
    curl \
    ca-certificates \
    procps && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Java configuration
ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-arm64

# Spark configuration
ENV SPARK_VERSION=4.1.2
ENV SPARK_HOME=/opt/spark

# Download and install Spark

# Download and install Apache Spark
RUN curl -fL \
    https://repo.huaweicloud.com/apache/spark/spark-4.1.2/spark-4.1.2-bin-hadoop3.tgz \
    -o /tmp/spark.tgz && \
    mkdir -p ${SPARK_HOME} && \
    tar -xzf /tmp/spark.tgz \
    --strip-components=1 \
    -C ${SPARK_HOME} && \
    rm /tmp/spark.tgz


# Configure PATH
ENV PATH="${JAVA_HOME}/bin:${SPARK_HOME}/bin:${PATH}"

USER astro
