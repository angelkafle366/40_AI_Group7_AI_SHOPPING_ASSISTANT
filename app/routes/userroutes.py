
from flask import Blueprint, request, jsonify
from app.controllers.usercontroller import UserController

user_bp = Blueprint("user", __name__, url_prefix="/api/users")


@user_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"message": "Invalid JSON data."}), 400

    response, status_code = UserController.register(data)

    return jsonify(response), status_code
