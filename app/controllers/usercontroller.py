
import pymysql
from werkzeug.security import generate_password_hash
from app.models.usermodel import create_user


class UserController:

    @staticmethod
    def register(data):

        full_name = data.get("full_name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        business_name = data.get("business_name", "").strip()

        if not all([full_name, email, password, business_name]):
            return {
                "message": "All fields are required."
            }, 400

        if len(password) < 8:
            return {
                "message": "Password must contain at least 8 characters."
            }, 400

        password_hash = generate_password_hash(password)

        try:
            result = create_user(
                full_name,
                email,
                password_hash,
                business_name
            )

            return {
                "message": "Account created successfully.",
                "user_id": result["user_id"],
                "business_id": result["business_id"]
            }, 201

        except pymysql.err.IntegrityError:
            return {
                "message": "This email is already registered."
            }, 409
