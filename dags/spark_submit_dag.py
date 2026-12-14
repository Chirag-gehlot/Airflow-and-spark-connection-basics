
from airflow.decorators import dag
from airflow.providers.apache.spark.operators.spark_submit import SparkSubmitOperator
from datetime import datetime


@dag(
    dag_id="spark_sales_processing",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    tags=["spark", "pyspark"]
)
def spark_sales_pipeline():

    SparkSubmitOperator(
    task_id="process_sales",
    application="/usr/local/airflow/dags/spark_job.py",
    conn_id="spark_default",
    name="AirflowSparkSalesJob",
    deploy_mode="client",
    conf={
        "spark.driver.host": "172.21.0.6",
        "spark.driver.bindAddress": "0.0.0.0",
        "spark.driver.port": "39001",
        "spark.blockManager.port": "39002",
        "spark.pyspark.python": "/usr/local/bin/python3"
    },
    verbose=True
)


spark_sales_pipeline()

