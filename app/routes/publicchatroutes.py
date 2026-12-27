import pymysql
from flask import Blueprint, current_app, jsonify, request

from app.controllers.publicchatcontroller import PublicChatController
from app.extensions import limiter


public_chat_bp = Blueprint(
    "public_chat",
    __name__,
    url_prefix="/api/public"
)


@public_chat_bp.route("/<token>/chat", methods=["POST"])
@limiter.limit("20 per minute")
def chat(token):
    try:
        result, status_code = PublicChatController.chat(
            token,
            request.get_json(silent=True)
        )
        return jsonify(result), status_code

    except pymysql.MySQLError:
        current_app.logger.exception("Public chatbot database error.")
        return jsonify({
            "success": False,
            "message": "Unable to process the chat message."
        }), 500
