from airflow import DAG
from airflow.decorators import task
from airflow.models import Variable
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
import pendulum
from datetime import datetime, timedelta
# Added the /include folder in the PYTHOPATH of the docker-compose.yml under the environment section.
from include.video_stats import get_playlist_id, get_video_data, get_video_ids, save_to_json, save_to_csv
from include.datawarehouse.dwh import process_staging_table, process_core_table
from dataquality.check_quality import yt_elt_data_quality

# Define the local timezone
local_tz = pendulum.timezone("America/Buenos_Aires")

# Set the db schemas
staging_schema = Variable.get("AIRFLOW_STAGING_SCHEMA")
core_schema = Variable.get("AIRFLOW_CORE_SCHEMA")

# Default arguments
default_args = {
    "owner": "pmombru",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "email": "pmombru@gmail.com",
    # "retries": 1,
    # "retry_delay": timedelta(minutes=5),
    "max_active_runs": 1,
    "dagrun_timeout": timedelta(hours=1),
    "start_date": datetime(2026, 1, 1, tzinfo=local_tz),
    # "end_date": datetime(2030, 1, 1, tzinfo=local_tz)
}

# Creates the DAG for saving the youtube data
with DAG(
    dag_id="fetch_data_from_youtube",
    default_args=default_args,
    description="DAG to fetch youtube data through the REST API",
    schedule="0 14 * * *",
    catchup=False
) as dag_fetch:
    # Define the tasks
    playlist_id = task(get_playlist_id)()
    video_ids = task(get_video_ids)(playlist_id=playlist_id)
    extracted_data = task(get_video_data)(video_ids=video_ids)
    save_to_json = task(save_to_json)(extracted_data=extracted_data)
    save_to_csv = task(save_to_csv)(extracted_data=extracted_data)

    trigger_update_db = TriggerDagRunOperator(
        task_id="trigger_update_db",
        trigger_dag_id="update_data_into_postgres_db"
    )

    # Define tasks dependencies
    playlist_id >> video_ids >> extracted_data >> [save_to_json, save_to_csv] >> trigger_update_db


# Creates the DAG
with DAG(
    dag_id="update_data_into_postgres_db",
    default_args=default_args,
    description="DAG to insert & update the youtube data in the postgresql db",
    schedule=None,  # "0 15 * * *",
    catchup=False
) as dag_update:
    # Define the tasks using the decorator function task() and the parameters
    upd_stg_table = task(process_staging_table)()
    upd_core_table = task(process_core_table)()

    trigger_quality_check = TriggerDagRunOperator(
        task_id="trigger_quality_check",
        trigger_dag_id="check_data_quality"
    )

    # Define tasks dependencies
    upd_stg_table >> upd_core_table >> trigger_quality_check


# Creates the DAG to check quality
with DAG(
    dag_id="check_data_quality",
    default_args=default_args,
    description="DAG for checking the data quality on youtube tables in potgresql DB",
    schedule=None,  # "0 16 * * *",
    catchup=False
) as dag_quality:
    # Define the tasks using the decorator function task() and the parameters
    staging_quality_check = yt_elt_data_quality(staging_schema)
    core_quality_check = yt_elt_data_quality(core_schema)

    # Define tasks dependencies
    staging_quality_check >> core_quality_check
