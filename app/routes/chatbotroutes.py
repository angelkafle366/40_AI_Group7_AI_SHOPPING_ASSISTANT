from flask import Blueprint, request, jsonify, session
from app.controllers.chatbotcontroller import ChatbotController
import uuid

chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/api/chatbot")

# US-22: RETRIEVE CONVERSATION HISTORY
@chatbot_bp.route("/history", methods=["GET"])
def get_conversation_history():

    conversation_history = session.get("conversation_history", [])

    return jsonify({
        "conversation_history": conversation_history
    }), 200

# US-22: START A NEW CONVERSATION
@chatbot_bp.route("/new-conversation", methods=["POST"])
def new_conversation():

    session.pop("conversation_history", None)
    session.pop("last_product", None)
    session.pop("preferences", None)
    session.pop("pending_budget", None)

    return jsonify({
        "message": "New conversation started successfully."
    }), 200

@chatbot_bp.route("/message", methods=["POST"])
def process_message():

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or "message" not in data:
        return jsonify({"error": "Message is required"}), 400

    message = data["message"]

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Message cannot be empty"}), 400

    last_product = session.get("last_product")
    preferences = session.get("preferences", [])
    pending_budget = session.get("pending_budget", False)

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        shopper_id = str(uuid.uuid4())
        session["shopper_id"] = shopper_id

    # US-25: Get selected language
    language = data.get("language", "en")

    if language not in ["en", "ne"]:
        language = "en"

    conversation_history = session.get("conversation_history", [])

    result = ChatbotController.process_message(
        message,
        last_product=last_product,
        shopper_id=shopper_id,
        preferences=preferences,
        language=language,
        pending_budget=pending_budget,
        conversation_history=conversation_history
    )

    if result is None:
        return jsonify({"error": "Message cannot be empty"}), 400

    # US-22: Store conversation history
    conversation_history = session.get("conversation_history", [])

    if not isinstance(conversation_history, list):
        conversation_history = []
        
    conversation_history.append({
        "user": message,
        "assistant" : result["response"]
    })
    session["conversation_history"] = conversation_history[-20:]

    if result.get("last_product"):
        session["last_product"] = result["last_product"]

    session["preferences"] = result.get("preferences", [])
    session["pending_budget"] = result.get("pending_budget", False)

    result.pop("last_product", None)
    result.pop("preferences", None)

    return jsonify(result), 200
