
from flask import Blueprint, jsonify, session, current_app
import pymysql

from app.auth import login_required
from app.controllers.chatbotpublishingcontroller import (
    ChatbotPublishingController
)


chatbot_publishing_bp = Blueprint(
    "chatbot_publishing",
    __name__,
    url_prefix="/api/publishing"
)


def handle_request(controller_method, *args):
    try:
        result, status_code = controller_method(*args)
        return jsonify(result), status_code

    except pymysql.MySQLError:
        current_app.logger.exception("Publishing database error.")
        return jsonify({
            "success": False,
            "message": "Unable to complete publishing operation."
        }), 500


@chatbot_publishing_bp.route("/<int:chatbot_id>", methods=["GET"])
@login_required(api=True)
def get_publish_details(chatbot_id):
    user_id = session.get("user_id")

    return handle_request(
        ChatbotPublishingController.get_publish_details,
        user_id,
        chatbot_id
    )


@chatbot_publishing_bp.route(
    "/<int:chatbot_id>/publish",
    methods=["POST"]
)
@login_required(api=True)
def publish_chatbot(chatbot_id):
    user_id = session.get("user_id")

    return handle_request(
        ChatbotPublishingController.publish_chatbot,
        user_id,
        chatbot_id
    )


@chatbot_publishing_bp.route(
    "/<int:chatbot_id>/unpublish",
    methods=["POST"]
)
@login_required(api=True)
def unpublish_chatbot(chatbot_id):
    user_id = session.get("user_id")

    return handle_request(
        ChatbotPublishingController.unpublish_chatbot,
        user_id,
        chatbot_id
    )
