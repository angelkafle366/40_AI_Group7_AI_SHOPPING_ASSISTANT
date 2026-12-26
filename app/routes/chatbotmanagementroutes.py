from flask import Blueprint, jsonify, request, session, current_app
import pymysql

from app.controllers.chatbotmanagementcontroller import (
    ChatbotManagementController
)


chatbot_management_bp = Blueprint(
    "chatbot_management",
    __name__,
    url_prefix="/api/chatbots"
)


def handle_controller_request(controller_method, *args):

    try:
        result, status_code = controller_method(*args)
        return jsonify(result), status_code

    except pymysql.MySQLError:
        current_app.logger.exception(
            "Chatbot management database error."
        )

        return jsonify({
            "success": False,
            "message": "Unable to complete chatbot operation."
        }), 500


# GET ALL CHATBOTS
@chatbot_management_bp.route("", methods=["GET"])
def get_chatbots():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    return handle_controller_request(
        ChatbotManagementController.get_chatbots,
        user_id
    )


# CREATE CHATBOT
@chatbot_management_bp.route("", methods=["POST"])
def create_chatbot():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    data = request.get_json(silent=True)

    return handle_controller_request(
        ChatbotManagementController.create_chatbot,
        user_id,
        data
    )


# EDIT CHATBOT
@chatbot_management_bp.route(
    "/<int:chatbot_id>",
    methods=["PUT"]
)
def edit_chatbot(chatbot_id):

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    data = request.get_json(silent=True)

    return handle_controller_request(
        ChatbotManagementController.update_chatbot,
        user_id,
        chatbot_id,
        data
    )


# ACTIVATE OR PAUSE CHATBOT
@chatbot_management_bp.route(
    "/<int:chatbot_id>/status",
    methods=["PATCH"]
)
def update_chatbot_status(chatbot_id):

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    data = request.get_json(silent=True)

    return handle_controller_request(
        ChatbotManagementController.update_status,
        user_id,
        chatbot_id,
        data
    )


# DELETE CHATBOT
@chatbot_management_bp.route(
    "/<int:chatbot_id>",
    methods=["DELETE"]
)
def delete_chatbot(chatbot_id):

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    return handle_controller_request(
        ChatbotManagementController.delete_chatbot,
        user_id,
        chatbot_id
    )