from flask import Blueprint, request, jsonify, session
from app.controllers.usercontroller import UserController

user_bp = Blueprint("user", __name__, url_prefix="/api/users")


@user_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"message": "Invalid JSON data."}), 400

    response, status_code = UserController.register(data)
    return jsonify(response), status_code


@user_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"message": "Invalid JSON data."}), 400

    response, status_code = UserController.login(data)

    if status_code == 200:
        session["user_id"] = response["user"]["user_id"]
        session["business_id"] = response["user"]["business_id"]
        session["user_name"] = response["user"]["full_name"]
        session["role"] = response["user"]["role"]

    return jsonify(response), status_code


@user_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "message": "Logged out successfully."
    }), 200