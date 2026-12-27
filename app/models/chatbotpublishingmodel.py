
import uuid

from app.models.database import get_db_connection


class ChatbotPublishingModel:

    @staticmethod
    def get_publish_details(user_id, chatbot_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        chatbot_id,
                        chatbot_name,
                        is_published,
                        public_token
                    FROM chatbots ch
                    INNER JOIN business_members bm
                        ON bm.business_id = ch.business_id
                    WHERE ch.chatbot_id = %s
                      AND bm.user_id = %s
                    LIMIT 1
                    """,
                    (chatbot_id, user_id)
                )

                return cursor.fetchone()

        finally:
            connection.close()

    @staticmethod
    def publish_chatbot(user_id, chatbot_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT ch.public_token
                    FROM chatbots ch
                    INNER JOIN business_members bm
                        ON bm.business_id = ch.business_id
                    WHERE ch.chatbot_id = %s
                      AND bm.user_id = %s
                    LIMIT 1
                    """,
                    (chatbot_id, user_id)
                )

                chatbot = cursor.fetchone()

                if not chatbot:
                    return None

                public_token = chatbot["public_token"]

                if not public_token:
                    public_token = str(uuid.uuid4())

                cursor.execute(
                    """
                    UPDATE chatbots
                    SET is_published = 1,
                        public_token = %s
                    WHERE chatbot_id = %s
                    """,
                    (public_token, chatbot_id)
                )

                connection.commit()

                return {
                    "is_published": True,
                    "public_token": public_token
                }

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def unpublish_chatbot(user_id, chatbot_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE chatbots ch
                    INNER JOIN business_members bm
                        ON bm.business_id = ch.business_id
                    SET ch.is_published = 0
                    WHERE ch.chatbot_id = %s
                      AND bm.user_id = %s
                    """,
                    (chatbot_id, user_id)
                )

                updated = cursor.rowcount > 0

                connection.commit()

                return updated

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
