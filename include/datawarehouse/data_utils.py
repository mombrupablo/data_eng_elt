from airflow.providers.postgres.hooks.postgres import PostgresHook
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import OperationalError, ProgrammingError, IntegrityError
import logging

logger = logging.getLogger("__name__")

table = "yt_api"


def get_conn_cursor():
    hook = PostgresHook(postgres_conn_id="postgres_db_yt_elt", database="elt_db")
    conn = hook.get_conn()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    return conn, cur


def close_conn_cursor(conn, cur):
    cur.close()
    conn.close()


def create_schema(schema):
    try:
        conn, cur = get_conn_cursor()
        schema_sql = f"CREATE SCHEMA IF NOT EXISTS {schema};"
        cur.execute(schema_sql)
        conn.commit()
        # cur.fetchone()
    except OperationalError as e:
        logger.error(f"Connection failed! Check host, network, or credentials. Details: {e}")
        raise
    except ProgrammingError as e:
        logger.error(f"SQL Syntax or Database structure error! Details: {e}")
        # Useful if you want to skip, log, or alert on a bad query
        raise
    except IntegrityError as e:
        logger.error(f"Data constraint violated (Unique key/Foreign key). Details: {e}")
        conn.rollback() # Rollback the transaction to keep the connection alive
        raise
    except psycopg2.Error as e:
        logger.error(f"A generic Postgres error occurred: {e}")
        raise
    finally:
        close_conn_cursor(conn, cur)


def create_table(schema):
    try:
        # logger.info(f"Entered into the create_table function with schema {schema}.............")
        conn, cur = get_conn_cursor()
        if schema == "staging":
            # logger.info(f"Entered into the schema == staging if branch..............")
            table_sql = f"""
                        CREATE TABLE IF NOT EXISTS {schema}.{table} (
                            "Video_ID" VARCHAR(11) PRIMARY kEY NOT NULL,
                            "Video_Title" TEXT NOT NULL,
                            "Upload_Date" TIMESTAMP NOT NULL,
                            "Duration" VARCHAR(20) NOT NULL,
                            "Video_Views" INT,
                            "Likes_Count" INT,
                            "Comments_Count" INT 
                        );"""
        else:
            table_sql = f"""
                        CREATE TABLE IF NOT EXISTS {schema}.{table} (
                            "Video_ID" VARCHAR(11) PRIMARY kEY NOT NULL,
                            "Video_Title" TEXT NOT NULL,
                            "Upload_Date" TIMESTAMP NOT NULL,
                            "Duration" VARCHAR(20) NOT NULL,
                            "Video_Type" VARCHAR(10) NOT NULL,
                            "Video_Views" INT,
                            "Likes_Count" INT,
                            "Comments_Count" INT
                        );"""
        cur.execute(table_sql)
        conn.commit()
        # cur.fetchone()
    except OperationalError as e:
        logger.error(f"Connection failed! Check host, network, or credentials. Details: {e}")
        raise
    except ProgrammingError as e:
        logger.error(f"SQL Syntax or Database structure error! Details: {e}")
        # Useful if you want to skip, log, or alert on a bad query
        raise
    except IntegrityError as e:
        logger.error(f"Data constraint violated (Unique key/Foreign key). Details: {e}")
        conn.rollback() # Rollback the transaction to keep the connection alive
        raise
    except psycopg2.Error as e:
        logger.error(f"A generic Postgres error occurred: {e}")
        raise
    finally:
        close_conn_cursor(conn, cur)


def get_video_ids(cur, schema):
    cur.execute(f"""SELECT "Video_ID" FROM {schema}.{table};""")
    ids = cur.fetchall()
    video_ids = [row["Video_ID"] for row in ids]
    return video_ids
