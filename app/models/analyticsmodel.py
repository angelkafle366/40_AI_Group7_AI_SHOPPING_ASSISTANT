
from app.models.database import get_db_connection


class AnalyticsModel:

    @staticmethod
    def get_analytics(user_id, start_date, end_date, today_start, tomorrow):

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                # Find the user's workspace.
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

                workspace = cursor.fetchone()

                if not workspace:
                    return None

                business_id = workspace["business_id"]

                # Count active chatbots.
                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM chatbots
                    WHERE business_id = %s
                    AND status = 'active'
                    """,
                    (business_id,)
                )

                active_chatbots = cursor.fetchone()["total"]

                # Count conversations in selected date range.
                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM conversations c
                    INNER JOIN chatbots ch
                        ON c.chatbot_id = ch.chatbot_id
                    WHERE ch.business_id = %s
                    AND c.started_at >= %s
                    AND c.started_at < %s
                    """,
                    (business_id, start_date, end_date)
                )

                total_conversations = cursor.fetchone()["total"]

                # Count messages in selected date range.
                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM messages m
                    INNER JOIN conversations c
                        ON m.conversation_id = c.conversation_id
                    INNER JOIN chatbots ch
                        ON c.chatbot_id = ch.chatbot_id
                    WHERE ch.business_id = %s
                    AND m.created_at >= %s
                    AND m.created_at < %s
                    """,
                    (business_id, start_date, end_date)
                )

                total_messages = cursor.fetchone()["total"]

                # Count messages today.
                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM messages m
                    INNER JOIN conversations c
                        ON m.conversation_id = c.conversation_id
                    INNER JOIN chatbots ch
                        ON c.chatbot_id = ch.chatbot_id
                    WHERE ch.business_id = %s
                    AND m.created_at >= %s
                    AND m.created_at < %s
                    """,
                    (business_id, today_start, tomorrow)
                )

                messages_today = cursor.fetchone()["total"]

                # Daily conversation activity.
                cursor.execute(
                    """
                    SELECT
                        DATE(c.started_at) AS activity_date,
                        COUNT(*) AS total
                    FROM conversations c
                    INNER JOIN chatbots ch
                        ON c.chatbot_id = ch.chatbot_id
                    WHERE ch.business_id = %s
                    AND c.started_at >= %s
                    AND c.started_at < %s
                    GROUP BY DATE(c.started_at)
                    ORDER BY activity_date ASC
                    """,
                    (business_id, start_date, end_date)
                )

                daily_conversations = cursor.fetchall()

                # Daily message activity.
                cursor.execute(
                    """
                    SELECT
                        DATE(m.created_at) AS activity_date,
                        COUNT(*) AS total
                    FROM messages m
                    INNER JOIN conversations c
                        ON m.conversation_id = c.conversation_id
                    INNER JOIN chatbots ch
                        ON c.chatbot_id = ch.chatbot_id
                    WHERE ch.business_id = %s
                    AND m.created_at >= %s
                    AND m.created_at < %s
                    GROUP BY DATE(m.created_at)
                    ORDER BY activity_date ASC
                    """,
                    (business_id, start_date, end_date)
                )

                daily_messages = cursor.fetchall()

                # Individual chatbot performance.
                cursor.execute(
                    """
                    SELECT
                        ch.chatbot_id,
                        ch.chatbot_name,
                        ch.status,
                        COUNT(DISTINCT c.conversation_id)
                            AS total_conversations,
                        COUNT(m.message_id) AS total_messages

                    FROM chatbots ch

                    LEFT JOIN conversations c
                        ON ch.chatbot_id = c.chatbot_id
                        AND c.started_at >= %s
                        AND c.started_at < %s

                    LEFT JOIN messages m
                        ON c.conversation_id = m.conversation_id
                        AND m.created_at >= %s
                        AND m.created_at < %s

                    WHERE ch.business_id = %s

                    GROUP BY
                        ch.chatbot_id,
                        ch.chatbot_name,
                        ch.status

                    ORDER BY total_messages DESC
                    """,
                    (
                        start_date,
                        end_date,
                        start_date,
                        end_date,
                        business_id
                    )
                )

                chatbot_performance = cursor.fetchall()

                # Convert dates into JSON-friendly strings.
                for item in daily_conversations:
                    item["activity_date"] = (
                        item["activity_date"].isoformat()
                    )

                for item in daily_messages:
                    item["activity_date"] = (
                        item["activity_date"].isoformat()
                    )

                return {
                    "stats": {
                        "active_chatbots": active_chatbots,
                        "total_conversations": total_conversations,
                        "total_messages": total_messages,
                        "messages_today": messages_today
                    },
                    "daily_conversations": daily_conversations,
                    "daily_messages": daily_messages,
                    "chatbot_performance": chatbot_performance
                }

        finally:
            connection.close()
