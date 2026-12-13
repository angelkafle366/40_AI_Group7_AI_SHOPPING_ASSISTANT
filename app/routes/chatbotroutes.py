from flask import Blueprint, request, jsonify
from app.controllers.chatbotcontroller import ChatbotController

chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/api/chatbot")


@chatbot_bp.route("/message", methods=["POST"])
def process_message():

    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "Message is required"}), 400

    result = ChatbotController.process_message(data["message"])

    if result is None:
        return jsonify({"error": "Message cannot be empty"}), 400

    return jsonify(result), 200