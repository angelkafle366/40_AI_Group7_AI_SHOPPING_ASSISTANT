
from app.models.database import get_db_connection


class ChatbotCustomizationModel:

    @staticmethod
    def has_access(user_id, chatbot_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT ch.chatbot_id
                    FROM chatbots ch
                    INNER JOIN business_members bm
                        ON bm.business_id = ch.business_id
                    WHERE ch.chatbot_id = %s
                      AND bm.user_id = %s
                    LIMIT 1
                    """,
                    (chatbot_id, user_id)
                )

                return cursor.fetchone() is not None
        finally:
            connection.close()

    @staticmethod
    def get_settings(chatbot_id):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        COALESCE(cs.bot_name, ch.chatbot_name) AS bot_name,
                        COALESCE(cs.header_text, 'How can we help you?') AS header_text,
                        COALESCE(cs.welcome_message, 'Hello! How can I help you today?') AS welcome_message,
                        COALESCE(cs.primary_color, '#10b981') AS primary_color,
                        COALESCE(cs.theme, 'light') AS theme,
                        COALESCE(cs.font_family, 'Arial') AS font_family,
                        COALESCE(cs.widget_position, 'right') AS widget_position,
                        COALESCE(cs.widget_size, 'medium') AS widget_size,
                        COALESCE(cs.launcher_icon, 'chat') AS launcher_icon,
                        COALESCE(cs.design_id, 'general') AS design_id
                    FROM chatbots ch
                    LEFT JOIN chatbot_settings cs
                        ON cs.chatbot_id = ch.chatbot_id
                    WHERE ch.chatbot_id = %s
                    """,
                    (chatbot_id,)
                )

                return cursor.fetchone()
        finally:
            connection.close()

    @staticmethod
    def save_settings(chatbot_id, settings):
        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO chatbot_settings (
                        chatbot_id,
                        bot_name,
                        header_text,
                        welcome_message,
                        primary_color,
                        theme,
                        font_family,
                        widget_position,
                        widget_size,
                        launcher_icon,
                        design_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        bot_name = VALUES(bot_name),
                        header_text = VALUES(header_text),
                        welcome_message = VALUES(welcome_message),
                        primary_color = VALUES(primary_color),
                        theme = VALUES(theme),
                        font_family = VALUES(font_family),
                        widget_position = VALUES(widget_position),
                        widget_size = VALUES(widget_size),
                        launcher_icon = VALUES(launcher_icon),
                        design_id = VALUES(design_id)
                    """,
                    (
                        chatbot_id,
                        settings["bot_name"],
                        settings["header_text"],
                        settings["welcome_message"],
                        settings["primary_color"],
                        settings["theme"],
                        settings["font_family"],
                        settings["widget_position"],
                        settings["widget_size"],
                        settings["launcher_icon"],
                        settings["design_id"]
                    )
                )

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
