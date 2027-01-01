from app.models.database import get_db_connection


class DashboardModel:

    @staticmethod
    def get_overview(user_id):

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

                # Count all conversations.
                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM conversations c
                    INNER JOIN chatbots ch
                        ON c.chatbot_id = ch.chatbot_id
                    WHERE ch.business_id = %s
                    """,
                    (business_id,)
                )

                total_conversations = cursor.fetchone()["total"]

                # Count messages in the current month.
                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM messages m
                    INNER JOIN conversations c
                        ON m.conversation_id = c.conversation_id
                    INNER JOIN chatbots ch
                        ON c.chatbot_id = ch.chatbot_id
                    WHERE ch.business_id = %s
                    AND m.created_at >= DATE_FORMAT(
                        CURRENT_DATE, '%%Y-%%m-01'
                    )
                    AND m.created_at < DATE_FORMAT(
                        CURRENT_DATE + INTERVAL 1 MONTH,
                        '%%Y-%%m-01'
                    )
                    """,
                    (business_id,)
                )

                monthly_messages = cursor.fetchone()["total"]

                # Count knowledge sources.
                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM knowledge_sources ks
                    INNER JOIN chatbots ch
                        ON ks.chatbot_id = ch.chatbot_id
                    WHERE ch.business_id = %s
                    """,
                    (business_id,)
                )

                knowledge_sources = cursor.fetchone()["total"]

                # Get the latest chatbots.
                cursor.execute(
                    """
                    SELECT chatbot_id, chatbot_name AS name, status, created_at
                    FROM chatbots
                    WHERE business_id = %s
                    ORDER BY created_at DESC
                    LIMIT 5
                    """,
                    (business_id,)
                )

                chatbots = cursor.fetchall()

                # Get the latest workspace activities.
                cursor.execute(
                    """
                    SELECT activity_type, description, created_at
                    FROM workspace_activities
                    WHERE business_id = %s
                    ORDER BY created_at DESC
                    LIMIT 5
                    """,
                    (business_id,)
                )

                activities = cursor.fetchall()

                # Convert dates into JSON-friendly strings.
                for chatbot in chatbots:
                    if chatbot["created_at"]:
                        chatbot["created_at"] = (
                            chatbot["created_at"].isoformat()
                        )

                for activity in activities:
                    if activity["created_at"]:
                        activity["created_at"] = (
                            activity["created_at"].isoformat()
                        )

                return {
                    "workspace": {
                        "business_id": business_id
                    },
                    "stats": {
                        "active_chatbots": active_chatbots,
                        "total_conversations": total_conversations,
                        "monthly_messages": monthly_messages,
                        "knowledge_sources": knowledge_sources
                    },
                    "usage": {
                        "messages_used": monthly_messages,
                        "message_limit": 1000,
                        "plan": "Free"
                    },
                    "chatbots": chatbots,
                    "recent_activity": activities
                }

        finally:
            connection.close()

    
    @staticmethod
    def get_admin_overview():

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                # Total registered clients
                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM users
                    WHERE role = 'client'
                """)
                total_clients = cursor.fetchone()["total"]

                # Total active chatbots across all businesses
                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM chatbots
                    WHERE status = 'active'
                """)
                active_chatbots = cursor.fetchone()["total"]

                # Total conversations across the platform
                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM conversations
                """)
                total_conversations = cursor.fetchone()["total"]

                # Total knowledge sources across the platform
                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM knowledge_sources
                """)
                knowledge_sources = cursor.fetchone()["total"]

                return {
                    "stats": {
                        "total_clients": total_clients,
                        "active_chatbots": active_chatbots,
                        "total_conversations": total_conversations,
                        "knowledge_sources": knowledge_sources
                    }
                }

        finally:
            connection.close()

    
    @staticmethod
    def get_all_clients():

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        u.user_id,
                        u.full_name,
                        u.email,
                        b.business_id,
                        b.business_name,
                        COUNT(DISTINCT c.chatbot_id) AS total_chatbots
                    FROM users u
                    LEFT JOIN business_members bm
                        ON u.user_id = bm.user_id
                    LEFT JOIN businesses b
                        ON bm.business_id = b.business_id
                    LEFT JOIN chatbots c
                        ON b.business_id = c.business_id
                    WHERE u.role = 'client'
                    GROUP BY
                        u.user_id,
                        u.full_name,
                        u.email,
                        b.business_id,
                        b.business_name
                    ORDER BY u.user_id DESC
                """)

                return cursor.fetchall()

        finally:
            connection.close()

    
    @staticmethod
    def get_client_details(user_id):

        connection = get_db_connection()

        try:
            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        u.user_id,
                        u.full_name,
                        u.email,
                        b.business_id,
                        b.business_name
                    FROM users u
                    LEFT JOIN business_members bm
                        ON u.user_id = bm.user_id
                    LEFT JOIN businesses b
                        ON bm.business_id = b.business_id
                    WHERE u.user_id = %s
                      AND u.role = 'client'
                    LIMIT 1
                """, (user_id,))

                client = cursor.fetchone()

                if not client:
                    return None

                cursor.execute("""
                    SELECT
                        chatbot_id,
                        chatbot_name,
                        description,
                        status,
                        is_published,
                        created_at
                    FROM chatbots
                    WHERE business_id = %s
                    ORDER BY created_at DESC
                """, (client["business_id"],))

                chatbots = cursor.fetchall()

                client["chatbots"] = chatbots

                return client

        finally:
            connection.close()


