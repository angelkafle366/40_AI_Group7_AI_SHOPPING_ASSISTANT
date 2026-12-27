
from flask import Blueprint

from app.controllers.chatbotcustomizationcontroller import (
    ChatbotCustomizationController
)

chatbot_customization_bp = Blueprint(
    "chatbot_customization",
    __name__
)


@chatbot_customization_bp.route(
    "/api/chatbots/<int:chatbot_id>/customization",
    methods=["GET"]
)
def get_customization(chatbot_id):
    return ChatbotCustomizationController.get_customization(chatbot_id)


@chatbot_customization_bp.route(
    "/api/chatbots/<int:chatbot_id>/customization",
    methods=["PUT"]
)
def save_customization(chatbot_id):
    return ChatbotCustomizationController.save_customization(chatbot_id)
