import pymysql
from flask import current_app

from app.models.database import get_db_connection


class PublicChatModel:

    @staticmethod
    def get_published_chatbot(token):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT chatbot_id, business_id
                    FROM chatbots
                    WHERE public_token = %s
                      AND is_published = 1
                    LIMIT 1
                    """,
                    (token,)
                )
                return cursor.fetchone()
        finally:
            connection.close()

    @staticmethod
    def get_conversation_messages(conversation_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT sender, message_text
                    FROM messages
                    WHERE conversation_id = %s
                    ORDER BY message_id
                    LIMIT %s
                    """,
                    (conversation_id, 200)
                )
                return cursor.fetchall()
        finally:
            connection.close()

    @staticmethod
    def get_conversation(visitor_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT conversation_id, chatbot_id
                    FROM conversations
                    WHERE visitor_id = %s
                    LIMIT 1
                    """,
                    (visitor_id,)
                )
                return cursor.fetchone()
        finally:
            connection.close()

    @staticmethod
    def create_conversation(chatbot_id, visitor_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO conversations (chatbot_id, visitor_id)
                    VALUES (%s, %s)
                    """,
                    (chatbot_id, visitor_id)
                )
                conversation_id = cursor.lastrowid

            connection.commit()
            return conversation_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def get_history(conversation_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT sender, message_text
                    FROM messages
                    WHERE conversation_id = %s
                    ORDER BY message_id DESC
                    LIMIT 20
                    """,
                    (conversation_id,)
                )
                return list(reversed(cursor.fetchall()))
        finally:
            connection.close()

    @staticmethod
    def get_knowledge_content(chatbot_id, business_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                try:
                    cursor.execute(
                        """
                        SELECT kc.chunk_text AS content
                        FROM knowledge_chunks kc
                        INNER JOIN chatbots ch
                            ON ch.chatbot_id = kc.chatbot_id
                        INNER JOIN knowledge_sources ks
                            ON ks.source_id = kc.source_id
                        WHERE ch.chatbot_id = %s
                          AND ch.business_id = %s
                          AND ks.processing_status = 'processed'
                        ORDER BY kc.source_id, kc.chunk_index
                        LIMIT 300
                        """,
                        (chatbot_id, business_id)
                    )
                except pymysql.err.ProgrammingError as error:
                    if not error.args or error.args[0] != 1146:
                        raise
                    current_app.logger.exception(
                        "Knowledge chunks table is missing; "
                        "falling back to processed source content."
                    )
                    chunks = []
                else:
                    chunks = [
                        item["content"]
                        for item in cursor.fetchall()
                        if item.get("content")
                    ]

                if chunks:
                    return chunks

                cursor.execute(
                    """
                    SELECT LEFT(ks.source_content, 50000) AS content
                    FROM knowledge_sources ks
                    INNER JOIN chatbots ch
                        ON ch.chatbot_id = ks.chatbot_id
                    WHERE ch.chatbot_id = %s
                      AND ch.business_id = %s
                      AND ks.processing_status = 'processed'
                      AND ks.source_content IS NOT NULL
                      AND ks.source_content <> ''
                    ORDER BY ks.source_id
                    LIMIT 20
                    """,
                    (chatbot_id, business_id)
                )
                return [
                    item["content"]
                    for item in cursor.fetchall()
                    if item.get("content")
                ]
        finally:
            connection.close()

    @staticmethod
    def save_exchange(conversation_id, user_message, bot_message):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO messages
                        (conversation_id, sender, message_text)
                    VALUES (%s, %s, %s)
                    """,
                    (conversation_id, "user", user_message)
                )
                cursor.execute(
                    """
                    INSERT INTO messages
                        (conversation_id, sender, message_text)
                    VALUES (%s, %s, %s)
                    """,
                    (conversation_id, "bot", bot_message)
                )

            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
