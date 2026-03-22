"""
Scheduled DAG for batch model retraining.
Runs every Sunday at 02:00 UTC.
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

default_args = {
    'owner': 'secops',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'retrain_pipeline',
    default_args=default_args,
    description='Automated retraining of IAM anomaly detection models',
    schedule_interval='0 2 * * 0', # Sunday 02:00
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['iam', 'ml'],
) as dag:

    # 1. Export Dataset
    export_dataset = BashOperator(
        task_id='export_dataset',
        bash_command='python /usr/src/app/feedback/dataset_exporter.py'
    )
    
    # 2. Extract Features
    extract_features = BashOperator(
        task_id='extract_features',
        bash_command='python /usr/src/app/features/feature_engineering.py'
    )
    
    # 3. Normalize Features
    normalize_features = BashOperator(
        task_id='normalize_features',
        bash_command='python /usr/src/app/features/normalization.py'
    )
    
    # 4. Train Models & Evaluate
    train_evaluate = BashOperator(
        task_id='train_evaluate',
        bash_command='python /usr/src/app/models/evaluate.py'
    )
    
    # Set dependencies
    export_dataset >> extract_features >> normalize_features >> train_evaluate
