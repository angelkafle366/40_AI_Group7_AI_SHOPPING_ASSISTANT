from flask import Blueprint, request, jsonify, session
from app.controllers.chatbotcontroller import ChatbotController

chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/api/chatbot")


@chatbot_bp.route("/message", methods=["POST"])
def process_message():

    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "Message is required"}), 400

    last_product = session.get("last_product")

    result = ChatbotController.process_message(
        data["message"],
        last_product=last_product
    )

    if result is None:
        return jsonify({"error": "Message cannot be empty"}), 400

    if result.get("last_product"):
        session["last_product"] = result["last_product"]

    result.pop("last_product", None)

    return jsonify(result), 200