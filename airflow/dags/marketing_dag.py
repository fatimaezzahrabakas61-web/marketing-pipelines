from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import sys

sys.path.append('/opt/airflow/transform')

from transform_marketing import pipeline_transform


with DAG(
    dag_id='marketing_pipeline_etl',
    start_date=datetime(2025, 1, 1),
    schedule_interval='@daily',
    catchup=False
) as dag:

    task_etl = PythonOperator(
        task_id='run_marketing_pipeline',
        python_callable=pipeline_transform
    )