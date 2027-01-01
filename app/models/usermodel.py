
from app.models.database import get_db_connection


def create_user(
    full_name,
    email,
    password_hash,
    business_name,
    business_type,
    business_description
):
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
                INSERT INTO businesses (
                    business_name,
                    business_type,
                    business_description
                )
                VALUES (%s, %s, %s)
                """,
                (
                    business_name,
                    business_type,
                    business_description
                )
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


def get_user_by_email(email):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    u.user_id,
                    u.full_name,
                    u.email,
                    u.password_hash,
                    u.role,
                    bm.business_id
                FROM users u
                LEFT JOIN business_members bm
                    ON u.user_id = bm.user_id
                WHERE u.email = %s
                LIMIT 1
                """,
                (email,)
            )

            return cursor.fetchone()

    finally:
        connection.close()
