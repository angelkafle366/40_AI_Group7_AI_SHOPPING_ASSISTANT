from flask import Blueprint, request, jsonify, session
from app.controllers.chatbotcontroller import ChatbotController


chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/api/chatbot")


@chatbot_bp.route("/message", methods=["POST"])
def process_message():

    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "Message is required"}), 400

    last_product = session.get("last_product")
    preferences = session.get("preferences", [])

    # US-22: Store conversation history
    conversation_history = session.get("conversation_history", [])
    conversation_history.append({
        "user": data["message"]
    })
    session["conversation_history"] = conversation_history[-20:]

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        import uuid
        shopper_id = str(uuid.uuid4())
        session["shopper_id"] = shopper_id

    result = ChatbotController.process_message(
    data["message"],
    last_product=last_product,
    shopper_id=shopper_id,
    preferences=preferences,
    language=data.get("language", "en")
)

    if result is None:
        return jsonify({"error": "Message cannot be empty"}), 400

    if result.get("last_product"):
        session["last_product"] = result["last_product"]

    session["preferences"] = result.get("preferences", [])

    result.pop("last_product", None)
    result.pop("preferences", None)

    return jsonify(result), 200