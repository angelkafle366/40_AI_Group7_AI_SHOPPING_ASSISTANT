
from app.models.database import get_db_connection


class KnowledgeBaseModel:

    @staticmethod
    def get_business_id(cursor, user_id):
        cursor.execute(
            """
            SELECT business_id
            FROM business_members
            WHERE user_id = %s
            ORDER BY business_id ASC
            LIMIT 1
            """,
            (user_id,)
        )

        result = cursor.fetchone()
        return result["business_id"] if result else None

    @staticmethod
    def get_sources(user_id, chatbot_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                business_id = KnowledgeBaseModel.get_business_id(
                    cursor, user_id
                )

                if business_id is None:
                    return None

                cursor.execute(
                    """
                    SELECT chatbot_id
                    FROM chatbots
                    WHERE chatbot_id = %s
                    AND business_id = %s
                    """,
                    (chatbot_id, business_id)
                )

                if not cursor.fetchone():
                    return None

                cursor.execute(
                    """
                    SELECT
                        source_id,
                        source_name AS name,
                        source_type,
                        processing_status AS status,
                        created_at
                    FROM knowledge_sources
                    WHERE chatbot_id = %s
                    ORDER BY created_at DESC
                    """,
                    (chatbot_id,)
                )

                sources = cursor.fetchall()

                for source in sources:
                    if source.get("created_at"):
                        source["created_at"] = (
                            source["created_at"].isoformat()
                        )

                return sources

        finally:
            connection.close()

    @staticmethod
    def create_source(user_id, chatbot_id, filename, source_type):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                business_id = KnowledgeBaseModel.get_business_id(
                    cursor, user_id
                )

                if business_id is None:
                    return None

                cursor.execute(
                    """
                    SELECT chatbot_id
                    FROM chatbots
                    WHERE chatbot_id = %s
                    AND business_id = %s
                    """,
                    (chatbot_id, business_id)
                )

                if not cursor.fetchone():
                    return None

                cursor.execute(
                    """
                    INSERT INTO knowledge_sources
                    (
                        chatbot_id,
                        source_name,
                        source_type,
                        processing_status
                    )
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        chatbot_id,
                        filename,
                        source_type,
                        "pending"
                    )
                )

                source_id = cursor.lastrowid
                connection.commit()

                return {
                    "source_id": source_id,
                    "business_id": business_id,
                    "chatbot_id": chatbot_id,
                    "name": filename,
                    "source_name": filename,
                    "source_type": source_type,
                    "status": "pending"
                }

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def update_source_content(
        user_id,
        chatbot_id,
        source_id,
        content,
        status
    ):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT ks.source_id
                    FROM knowledge_sources ks
                    INNER JOIN chatbots ch
                        ON ks.chatbot_id = ch.chatbot_id
                    INNER JOIN business_members bm
                        ON ch.business_id = bm.business_id
                    WHERE ks.source_id = %s
                    AND ks.chatbot_id = %s
                    AND bm.user_id = %s
                    """,
                    (source_id, chatbot_id, user_id)
                )

                if not cursor.fetchone():
                    return False

                cursor.execute(
                    """
                    UPDATE knowledge_sources
                    SET source_content = %s,
                        processing_status = %s
                    WHERE source_id = %s
                    AND chatbot_id = %s
                    """,
                    (content, status, source_id, chatbot_id)
                )

                connection.commit()
                return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def delete_source(user_id, source_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                business_id = KnowledgeBaseModel.get_business_id(
                    cursor, user_id
                )

                if business_id is None:
                    return None

                cursor.execute(
                    """
                    SELECT
                        ks.source_id,
                        ks.chatbot_id,
                        ks.source_type,
                        ks.source_name,
                        ch.business_id
                    FROM knowledge_sources ks
                    INNER JOIN chatbots ch
                        ON ks.chatbot_id = ch.chatbot_id
                    WHERE ks.source_id = %s
                    AND ch.business_id = %s
                    """,
                    (source_id, business_id)
                )

                source = cursor.fetchone()

                if not source:
                    return None

                cursor.execute(
                    """
                    DELETE FROM knowledge_sources
                    WHERE source_id = %s
                    """,
                    (source_id,)
                )

                connection.commit()
                return source

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
