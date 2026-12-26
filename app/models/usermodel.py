
from app.models.database import get_db_connection


def create_user(full_name, email, password_hash, business_name):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO users (full_name, email, password_hash)
                VALUES (%s, %s, %s)
                """,
                (full_name, email, password_hash)
            )

            user_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO businesses (business_name)
                VALUES (%s)
                """,
                (business_name,)
            )

            business_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO business_members
                (business_id, user_id, role)
                VALUES (%s, %s, %s)
                """,
                (business_id, user_id, "owner")
            )

        connection.commit()

        return {
            "user_id": user_id,
            "business_id": business_id
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
