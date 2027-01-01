from app.models.database import get_db_connection


class ChatbotManagementModel:

    @staticmethod
    def get_business_id(cursor, user_id):

        cursor.execute(
            """
            SELECT business_id
            FROM business_members
            WHERE user_id = %s
            LIMIT 1
            """,
            (user_id,)
        )

        result = cursor.fetchone()

        if not result:
            return None

        return result["business_id"]

    @staticmethod
    def serialize_chatbot(chatbot):

        if chatbot and chatbot.get("created_at"):
            chatbot["created_at"] = chatbot["created_at"].isoformat()

        return chatbot

    @staticmethod
    def get_all_chatbots(user_id):

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                business_id = ChatbotManagementModel.get_business_id(
                    cursor, user_id
                )

                if business_id is None:
                    return None

                cursor.execute(
                    """
                    SELECT chatbot_id,
                           chatbot_name AS name,
                           description,
                           status,
                           created_at
                    FROM chatbots
                    WHERE business_id = %s
                    ORDER BY created_at DESC
                    """,
                    (business_id,)
                )

                chatbots = cursor.fetchall()

                return [
                    ChatbotManagementModel.serialize_chatbot(bot)
                    for bot in chatbots
                ]

        finally:
            connection.close()

    @staticmethod
    def create_chatbot(user_id, name, description):

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                business_id = ChatbotManagementModel.get_business_id(
                    cursor, user_id
                )

                if business_id is None:
                    return None

                cursor.execute(
                    """
                    INSERT INTO chatbots
                    (business_id, chatbot_name, description, status)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (business_id, name, description, "inactive")
                )

                chatbot_id = cursor.lastrowid

                cursor.execute(
                    """
                    SELECT chatbot_id,
                           chatbot_name AS name,
                           description,
                           status,
                           created_at
                    FROM chatbots
                    WHERE chatbot_id = %s
                    AND business_id = %s
                    """,
                    (chatbot_id, business_id)
                )

                chatbot = cursor.fetchone()

                connection.commit()

                return ChatbotManagementModel.serialize_chatbot(chatbot)

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def update_chatbot(user_id, chatbot_id, name, description):

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                business_id = ChatbotManagementModel.get_business_id(
                    cursor, user_id
                )

                if business_id is None:
                    return None

                cursor.execute(
                    """
                    UPDATE chatbots
                    SET chatbot_name = %s,
                        description = %s
                    WHERE chatbot_id = %s
                    AND business_id = %s
                    """,
                    (name, description, chatbot_id, business_id)
                )

                cursor.execute(
                    """
                    SELECT chatbot_id,
                           chatbot_name AS name,
                           description,
                           status,
                           created_at
                    FROM chatbots
                    WHERE chatbot_id = %s
                    AND business_id = %s
                    """,
                    (chatbot_id, business_id)
                )

                chatbot = cursor.fetchone()

                connection.commit()

                return ChatbotManagementModel.serialize_chatbot(chatbot)

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def update_chatbot_status(user_id, chatbot_id, status):

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                business_id = ChatbotManagementModel.get_business_id(
                    cursor, user_id
                )

                if business_id is None:
                    return None

                cursor.execute(
                    """
                    UPDATE chatbots
                    SET status = %s
                    WHERE chatbot_id = %s
                    AND business_id = %s
                    """,
                    (status, chatbot_id, business_id)
                )

                cursor.execute(
                    """
                    SELECT chatbot_id,
                           chatbot_name AS name,
                           description,
                           status,
                           created_at
                    FROM chatbots
                    WHERE chatbot_id = %s
                    AND business_id = %s
                    """,
                    (chatbot_id, business_id)
                )

                chatbot = cursor.fetchone()

                connection.commit()

                return ChatbotManagementModel.serialize_chatbot(chatbot)

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def delete_chatbot(user_id, chatbot_id):

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                business_id = ChatbotManagementModel.get_business_id(
                    cursor, user_id
                )

                if business_id is None:
                    return False

                cursor.execute(
                    """
                    DELETE FROM chatbots
                    WHERE chatbot_id = %s
                    AND business_id = %s
                    """,
                    (chatbot_id, business_id)
                )

                deleted = cursor.rowcount > 0

                connection.commit()

                return deleted

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()