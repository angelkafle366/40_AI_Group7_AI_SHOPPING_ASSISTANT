
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
from app.models.usermodel import create_user, get_user_by_email


class UserController:

    @staticmethod
    def register(data):

        full_name = data.get("full_name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        business_name = data.get("business_name", "").strip()
        business_type = data.get("business_type", "").strip()
        business_description = data.get("business_description", "").strip()

        if not all([
            full_name,
            email,
            password,
            business_name,
            business_type,
            business_description
        ]):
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
                business_name,
                business_type,
                business_description   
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

    @staticmethod
    def login(data):

        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not email or not password:
            return {
                "message": "Email and password are required."
            }, 400

        user = get_user_by_email(email)

        if not user or not check_password_hash(
            user["password_hash"], password
        ):
            return {
                "message": "Invalid email or password."
            }, 401

        return {
            "message": "Login successful.",
            "user": {
                "user_id": user["user_id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "business_id": user["business_id"],
                "role": user["role"]
            }
        }, 200
