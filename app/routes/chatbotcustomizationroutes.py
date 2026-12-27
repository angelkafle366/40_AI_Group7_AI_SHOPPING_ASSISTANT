
from flask import Blueprint, session

from app.auth import login_required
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
@login_required(api=True)
def get_customization(chatbot_id):
    return ChatbotCustomizationController.get_customization(
        session.get("user_id"), chatbot_id
    )


@chatbot_customization_bp.route(
    "/api/chatbots/<int:chatbot_id>/customization",
    methods=["PUT"]
)
@login_required(api=True)
def save_customization(chatbot_id):
    return ChatbotCustomizationController.save_customization(
        session.get("user_id"), chatbot_id
    )
