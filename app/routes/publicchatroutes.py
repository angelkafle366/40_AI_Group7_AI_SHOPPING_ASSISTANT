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


@public_chat_bp.route("/<token>/config", methods=["GET"])
@limiter.limit("60 per minute")
def embed_config(token):
    try:
        result, status_code = PublicChatController.embed_config(token)
        response = jsonify(result)
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Cache-Control"] = "no-store"
        return response, status_code

    except pymysql.MySQLError:
        current_app.logger.exception("Public chatbot config database error.")
        response = jsonify({
            "success": False,
            "message": "Unable to load chatbot configuration."
        })
        response.headers["Access-Control-Allow-Origin"] = "*"
        return response, 500


@public_chat_bp.route(
    "/<token>/history/<conversation_id>",
    methods=["GET"]
)
@limiter.limit("60 per minute")
def get_history(token, conversation_id):
    try:
        result, status_code = PublicChatController.get_history(
            token,
            conversation_id
        )
        return jsonify(result), status_code

    except pymysql.MySQLError:
        current_app.logger.exception("Public chatbot history database error.")
        return jsonify({
            "success": False,
            "message": "Unable to load conversation history."
        }), 500
