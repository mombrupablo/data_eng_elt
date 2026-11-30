from include.datawarehouse.data_utils import (
    get_conn_cursor,
    close_conn_cursor,
    create_schema,
    create_table,
    get_video_ids
)
from include.datawarehouse.data_loading import load_data
from include.datawarehouse.data_modifications import (
    insert_rows,
    update_rows,
    delete_rows
)
from include.datawarehouse.data_transformation import get_video_type
import logging


logger = logging.getLogger(__name__)
table = "yt_api"


# @task
def process_staging_table():
    schema = "staging"
    comm, cur = None, None
    try:
        # Connect to the postgreSQL db and get connection object and cursor object.
        conn, cur = get_conn_cursor()

        # load the data from the json file created by the module /include/video_stats.py.
        YT_data = load_data()

        # Creates the schema in the postgreSQL db.
        create_schema(schema)

        # Creates the table in the schema.
        create_table(schema)

        # Get the video ids from the table.
        table_video_ids = get_video_ids(cur, schema)

        for row in YT_data:
            file_row_video_id = row["videoId"]
            if len(table_video_ids) == 0:
                insert_rows(conn, cur, schema, row)
            else:
                if file_row_video_id in table_video_ids:
                    update_rows(conn, cur, schema, row)
                else:
                    insert_rows(conn, cur, schema, row)

        # Add all the ids from the json file into a list
        ids_in_json = {row["videoId"] for row in YT_data}

        # Use the sets difference to identify those video ids that exist in the table 
        # but not in the json file
        ids_to_delete = set(table_video_ids) - ids_in_json

        # Deletes from the table the video ids not found in the json file
        if ids_to_delete:
            delete_rows(conn, cur, schema, ids_to_delete)

        logger.info(f"{schema}.{table} table update completed.")

    except Exception as e:
        logger.error(f"An error has occured during the update of table {schema}.{table}")
        raise e
    finally:
        if conn and cur:
            close_conn_cursor(conn, cur)


# @task
def process_core_table():
    schema = "core"
    try:
        # Connect to the postgreSQL db and get connection object and cursor object.
        conn, cur = get_conn_cursor()

        # Creates the schema in the postgreSQL db.
        create_schema(schema)

        # Creates the table in the schema.
        create_table(schema)

        # Get the video ids from the table.
        core_video_ids = get_video_ids(cur, schema)

        # Retrieves the staging data into the core table.
        retrieve_sql = f"SELECT * FROM staging.{table}"
        cur.execute(retrieve_sql)
        stg_records = cur.fetchall()

        stg_video_ids = []

        for row in stg_records:
            # Calculates and includes the video type key for the row in the json file.
            row = get_video_type(row)

            stg_video_id = row["Video_ID"]

            stg_video_ids.append(stg_video_id)

            if len(stg_records) == 0:
                # Inserts the row into the core table
                insert_rows(conn, cur, schema, row)
            else:
                if stg_video_id in core_video_ids:
                    update_rows(conn, cur, schema, row)
                else:
                    insert_rows(conn, cur, schema, row)

        # Use the sets difference to identify those video ids that exist in the core table 
        # but not in the staging file
        ids_to_delete = set(core_video_ids) - set(stg_video_ids)

        # Deletes from the table the video ids not found in the json file
        if ids_to_delete:
            delete_rows(conn, cur, schema, ids_to_delete)

        logger.info(f"{schema}.{table} table update completed.")

    except Exception as e:
        logger.error(f"An error has occured during the update of table {schema}.{table}")
        raise e
    finally:
        if conn and cur:
            close_conn_cursor(conn, cur)
