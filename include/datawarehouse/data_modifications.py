import psycopg2
from psycopg2 import OperationalError, ProgrammingError, IntegrityError
import logging

logger = logging.getLogger(__name__)
table = "yt_api"


def insert_rows(conn, cur, schema, row):
    logger.info(row)
    try:
        if schema == "staging":
            video_id = "videoId"
            insert_sql = f"""
                INSERT INTO {schema}.{table} ("Video_ID", "Upload_Date", "Video_Title", "Duration", "Video_Views", "Likes_Count", "Comments_Count")
                VALUES (%(videoId)s, %(publishedAt)s, %(title)s, %(duration)s, %(viewCount)s, %(likeCount)s, %(commentCount)s)
            """
        else:
            video_id = "Video_ID"
            insert_sql = f"""
                INSERT INTO {schema}.{table} ("Video_ID", "Upload_Date", "Video_Title", "Duration", "Video_Type", "Video_Views", "Likes_Count", "Comments_Count") 
                VALUES (%(Video_ID)s, %(Upload_Date)s, %(Video_Title)s, %(Duration)s, %(Video_Type)s, %(Video_Views)s, %(Likes_Count)s, %(Comments_Count)s)"""
        logger.info(insert_sql)
        cur.execute(insert_sql, row)
        conn.commit()
        logger.info(f"Inserted row with video id: {row[video_id]}")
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
        logger.error(f"Error inserting row with video id: {row[video_id]}")
        logger.error(f"Código de estado SQL (SQLSTATE): {e.pgcode}")

        if e.diag:
            logger.error(f"Mensaje principal: {e.diag.message_primary}")
            logger.error(f"Detalle específico: {e.diag.message_detail}")
            logger.error(f"Sugerencia (Hint): {e.diag.message_hint}")
            logger.error(f"Tabla afectada: {e.diag.table_name}")
            logger.error(f"Columna afectada: {e.diag.column_name}")
            logger.error(f"Restricción violada (Constraint): {e.diag.constraint_name}")
            logger.error(f"Tipo de dato involucrado: {e.diag.datatype_name}")
            logger.error(f"Posición del error en el query string: {e.diag.statement_position}")
        raise


def update_rows(conn, cur, schema, row):
    try:
        if schema == "staging":
            video_id = "videoId"
            video_title = "title"
            upload_date = "publishedAt"
            views_count = "viewCount"
            likes_count = "likeCount"
            comments_count = "commentCount"
        else:
            video_id = "Video_ID"
            video_title = "Video_Title"
            upload_date = "Upload_Date"
            views_count = "Video_Views"
            likes_count = "Likes_Count"
            comments_count = "Comments_Count"

        update_sql = f"""UPDATE {schema}.{table} SET
                            "Video_Title" = %({video_title})s,
                            "Video_Views" = %({views_count})s,
                            "Likes_Count" = %({likes_count})s,
                            "Comments_Count" = %({comments_count})s
                        WHERE "Video_ID" = %({video_id})s AND "Upload_Date" = %({upload_date})s
                    """
        logger.info(update_sql)
        cur.execute(update_sql, row)
        conn.commit()
        logger.info(f"Updated row with video id: {row[video_id]}")
    except Exception as e:
        logger.error(f"Error updating row with video id: {row[video_id]}")
        raise e


def delete_rows(conn, cur, schema, ids_to_delete):
    try:
        ids_to_delete = f"""({",".join([f"'{id}'" for id in ids_to_delete])})"""
        delete_sql = f"""DELETE FROM {schema}.{table}
                        WHERE "Video_ID" IN {ids_to_delete}
                    """
        cur.execute(delete_sql)
        conn.commit()
        # logger.info(f"Deleted row with video id: {row[video_id]}")
    except Exception as e:
        # logger.error(f"Error deleting row with video id: {row[video_id]}")
        raise e
