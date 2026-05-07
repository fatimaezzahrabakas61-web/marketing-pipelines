from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import sys
# On importe votre logique de nettoyage
sys.path.append('/opt/airflow/app')
from data_cleaner import load_and_preprocess

def run_etl():
    # 1. Extraction (Depuis le dossier uploads/)
    # 2. Transformation
    df = load_and_preprocess('/opt/airflow/uploads/marketing_clean.csv')
    # 3. Chargement (Vers le dossier data utilisé par Streamlit)
    df.to_csv('/opt/airflow/data/marketing_clean.csv', index=False)

with DAG('marketing_pipeline_etl', start_date=datetime(2023, 1, 1), schedule_interval='@daily') as dag:
    task_etl = PythonOperator(
        task_id='clean_and_load_marketing_data',
        python_callable=run_etl
    )