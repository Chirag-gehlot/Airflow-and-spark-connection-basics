# Airflow and Apache Spark Integration

## Overview

This project demonstrates how to integrate **Apache Airflow with an Apache Spark Standalone Cluster** to orchestrate and execute distributed data processing jobs.

Apache Airflow is used to define, schedule, and monitor workflows, while Apache Spark handles distributed data processing.

The integration is implemented using Airflow's `SparkSubmitOperator`, which submits Spark applications from Airflow to a separately running Spark cluster.

The project uses Docker to containerize the Spark Master and Worker, while Apache Airflow runs through the Astronomer CLI.

## Architecture

```text
                 Apache Airflow
                (Astronomer CLI)
                       |
                       |
                SparkSubmitOperator
                       |
                       |
                 Spark Master
                 (Port 7077)
                       |
                       |
                 Spark Worker
                 (2 Cores, 2 GB)
                       |
                       |
                 Spark Application
                  (spark_job.py)
```

### Components

- **Apache Airflow:** Orchestrates and monitors the Spark processing workflow.
- **SparkSubmitOperator:** Submits Spark applications to the Spark cluster.
- **Spark Master:** Coordinates the Spark cluster and manages available resources.
- **Spark Worker:** Executes tasks assigned by the Spark Master.
- **Docker:** Runs the Spark Master and Worker in separate containers.
- **Astronomer CLI:** Manages the local Airflow development environment.

## Technologies Used

- Apache Airflow
- Apache Spark 4.1.2
- PySpark
- Python 3.14
- Java 21
- Docker and Docker Compose
- Astronomer CLI
- Spark Standalone Cluster

## Project Structure

```text
Spark and airflow/
│
├── dags/
│   └── spark_job.py
│
├── tests/
│
├── Dockerfile
├── Dockerfile.spark
├── docker-compose.spark.yml
├── requirements.txt
├── packages.txt
├── .dockerignore
├── .gitignore
└── README.md
```

### Important Files

- `dags/spark_job.py`: Contains the PySpark application submitted by Airflow.
- `Dockerfile`: Defines the Airflow environment.
- `Dockerfile.spark`: Builds a custom Spark image with Java 21 and Python 3.14.
- `docker-compose.spark.yml`: Defines the Spark Master and Worker services.
- `requirements.txt`: Contains the Python dependencies required by Airflow.

## Configuration

### 1. Spark Cluster Configuration

The Spark cluster consists of two Docker containers:

**Spark Master**
- Container name: `spark-master`
- Spark Master URL: `spark://spark-master:7077`
- Web UI: `http://localhost:8081`

**Spark Worker**
- Container name: `spark-worker`
- Cores: 2
- Memory: 2 GB
- Web UI: `http://localhost:8082`

Both containers are connected to the same Docker network used by Airflow.

### 2. Airflow Spark Connection

A Spark connection is configured in the Airflow UI.

| Field | Value |
|---|---|
| Connection ID | `spark_default` |
| Connection Type | Spark |
| Host | `spark://spark-master` |
| Port | `7077` |

This connection allows Airflow to communicate with the Spark Master.

### 3. Spark Driver Configuration

The Spark job runs in client deploy mode, meaning the Spark driver runs inside the Airflow scheduler container.

The following configurations are used:

```python
conf={
    "spark.driver.host": "172.21.0.6",
    "spark.driver.bindAddress": "0.0.0.0",
    "spark.driver.port": "39001",
    "spark.blockManager.port": "39002",
    "spark.pyspark.python": "/usr/local/bin/python3"
}
```

**Note:** The driver IP address is specific to the current Docker environment. It may change when the Airflow scheduler container is recreated.

## How to Run the Project

### Prerequisites

Make sure you have installed:

- Docker Desktop
- Astronomer CLI
- Git

### Step 1: Start Airflow

From the project directory, run:

```bash
astro dev start
```

This starts the local Airflow environment.

Access the Airflow UI:

```text
http://localhost:8080
```

### Step 2: Build the Custom Spark Image

Build the custom Spark image:

```bash
docker build -f Dockerfile.spark -t spark-custom:4.1.2-python3.14 .
```

### Step 3: Start the Spark Cluster

Run:

```bash
docker compose -f docker-compose.spark.yml up -d
```

To check running containers:

```bash
docker ps
```

### Step 4: Verify Spark Cluster

Open the Spark Master UI:

```text
http://localhost:8081
```

Open the Spark Worker UI:

```text
http://localhost:8082
```

Make sure the Worker is successfully registered with the Master.

### Step 5: Trigger the Airflow DAG

Open the Airflow UI and enable the DAG:

```text
spark_sales_processing
```

Trigger the DAG manually.

Airflow submits the PySpark application to the Spark Master using `SparkSubmitOperator`.

### Step 6: Monitor Execution

Monitor the task execution through the Airflow UI.

You can also inspect the Spark Master UI to verify that the application has been submitted and executed.

## Stopping the Environment

Stop the Spark containers:

```bash
docker compose -f docker-compose.spark.yml down
```

Stop the Airflow environment:

```bash
astro dev stop
```

## Mistakes Faced and How We Resolved Them

During the integration process, we encountered several configuration and connectivity issues.

### 1. Python Version Mismatch

**Problem:**

Initially, the Spark Worker and Airflow scheduler were using different Python versions.

- Airflow scheduler: Python 3.14
- Spark Worker: Python 3.10

This caused compatibility issues when executing PySpark applications.

**Solution:**

Created a custom Spark Docker image using Python 3.14 and Java 21.

This ensured that the Spark Master and Worker used compatible runtime environments.

### 2. Incorrect Docker Compose Configuration

**Problem:**

The `environment` section in the Spark Worker service was incorrectly indented in the Docker Compose file.

This caused configuration issues.

**Solution:**

Corrected the YAML indentation and ensured that the environment variables were defined under the Spark Worker service.

### 3. Spark Master Connectivity

**Problem:**

Airflow initially needed to communicate with the Spark Master running in a separate Docker container.

**Solution:**

Connected the Spark Master and Worker containers to the existing Airflow Docker network.

Configured the Airflow Spark connection using:

```text
spark://spark-master:7077
```

Verified connectivity from the Airflow scheduler using Python socket communication.

### 4. Spark Driver RPC URL Error

**Problem:**

The Spark application failed with the following error:

```text
org.apache.spark.SparkException:
Invalid Spark URL:
spark://CoarseGrainedScheduler@spark-and-airflow_68adb4-scheduler-1:39001
```

The generated driver RPC URL contained the Airflow scheduler's Docker container name, which included underscores and was rejected by Spark's RPC URL parser.

**Solution:**

Retrieved the Airflow scheduler's Docker IP address:

```bash
docker inspect spark-and-airflow_68adb4-scheduler-1 \
  --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'
```

Used the returned IP address (`172.21.0.6`) as the Spark driver host instead of the container name.

Also configured fixed driver and BlockManager ports:

```python
"spark.driver.host": "172.21.0.6",
"spark.driver.bindAddress": "0.0.0.0",
"spark.driver.port": "39001",
"spark.blockManager.port": "39002"
```

This resolved the driver communication issue, and the Spark application executed successfully.

## Final Outcome

Successfully integrated Apache Airflow with a Dockerized Apache Spark Standalone Cluster.

The project demonstrates how to:

- Orchestrate Spark jobs using Apache Airflow.
- Submit PySpark applications using `SparkSubmitOperator`.
- Configure Spark Master and Worker containers.
- Establish communication between separate Docker containers.
- Configure Spark driver networking for client deploy mode.
- Monitor Spark application execution through Airflow and Spark Web UIs.

## Future Improvements

- Replace the hardcoded Spark driver IP with a stable Docker network alias or dynamically configured hostname.
- Add more complex batch data processing workflows.
- Integrate a data source such as PostgreSQL or Google Cloud Storage.
- Add automated retries and failure handling in Airflow.
- Explore deploying Spark jobs on cloud infrastructure.