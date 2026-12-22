from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

with DAG(
    dag_id="countries_etl",
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "oybek",
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["etl", "countries"],
) as dag:

    run_main = BashOperator(
        task_id="run_main",
        bash_command="python /opt/airflow/scripts/main.py",
    )