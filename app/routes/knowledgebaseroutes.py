from flask import Blueprint, jsonify, request, session, current_app
import pymysql

from app.controllers.knowledgebasecontroller import (
    KnowledgeBaseController
)


knowledge_bp = Blueprint(
    "knowledge",
    __name__,
    url_prefix="/api"
)


def handle_knowledge_request(function, *args):

    try:
        result, status_code = function(*args)
        return jsonify(result), status_code

    except pymysql.MySQLError:

        current_app.logger.exception(
            "Knowledge Base database error."
        )

        return jsonify({
            "success": False,
            "message": "Unable to complete the Knowledge Base operation."
        }), 500

    except OSError:

        current_app.logger.exception(
            "Knowledge Base file storage error."
        )

        return jsonify({
            "success": False,
            "message": "Unable to access document storage."
        }), 500


# =====================================
# GET DOCUMENTS FOR A CHATBOT
# =====================================

@knowledge_bp.route(
    "/chatbots/<int:chatbot_id>/knowledge",
    methods=["GET"]
)
def get_knowledge_sources(chatbot_id):

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    return handle_knowledge_request(
        KnowledgeBaseController.get_sources,
        user_id,
        chatbot_id
    )


# =====================================
# UPLOAD DOCUMENT
# =====================================

@knowledge_bp.route(
    "/chatbots/<int:chatbot_id>/knowledge",
    methods=["POST"]
)
def upload_knowledge_source(chatbot_id):

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    uploaded_file = request.files.get("file")

    return handle_knowledge_request(
        KnowledgeBaseController.upload_source,
        user_id,
        chatbot_id,
        uploaded_file
    )


# =====================================
# DELETE DOCUMENT
# =====================================

@knowledge_bp.route(
    "/knowledge/<int:source_id>",
    methods=["DELETE"]
)
def delete_knowledge_source(source_id):

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in first."
        }), 401

    return handle_knowledge_request(
        KnowledgeBaseController.delete_source,
        user_id,
        source_id
    )