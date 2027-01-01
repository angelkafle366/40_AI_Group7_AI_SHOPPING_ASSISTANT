
import re
from flask import current_app, request, jsonify

from app.models.chatbotcustomizationmodel import ChatbotCustomizationModel
from app.service.chatbotdesigns import get_chatbot_designs


class ChatbotCustomizationController:

    @staticmethod
    def get_customization(user_id, chatbot_id):
        try:
            if not ChatbotCustomizationModel.has_access(user_id, chatbot_id):
                return jsonify({
                    "success": False,
                    "message": "Chatbot not found or access denied."
                }), 404

            settings = ChatbotCustomizationModel.get_settings(chatbot_id)

            return jsonify({
                "success": True,
                "settings": settings
            }), 200

        except Exception:
            current_app.logger.exception(
                "Could not load chatbot customization settings."
            )
            return jsonify({
                "success": False,
                "message": "Could not load customization settings."
            }), 500

    @staticmethod
    def save_customization(user_id, chatbot_id):
        try:
            if not ChatbotCustomizationModel.has_access(user_id, chatbot_id):
                return jsonify({
                    "success": False,
                    "message": "Chatbot not found or access denied."
                }), 404

            data = request.get_json(silent=True)

            if not isinstance(data, dict):
                return jsonify({
                    "success": False,
                    "message": "Invalid request data."
                }), 400

            settings = {
                "bot_name": str(data.get("bot_name", "")).strip(),
                "header_text": str(data.get("header_text", "")).strip(),
                "welcome_message": str(data.get("welcome_message", "")).strip(),
                "primary_color": str(data.get("primary_color", "")).strip(),
                "theme": str(data.get("theme", "")).strip(),
                "font_family": str(data.get("font_family", "")).strip(),
                "widget_position": str(data.get("widget_position", "")).strip(),
                "widget_size": str(data.get("widget_size", "")).strip(),
                "launcher_icon": str(data.get("launcher_icon", "")).strip(),
                "design_id": str(data.get("design_id", "general")).strip()
            }

            if not settings["bot_name"] or len(settings["bot_name"]) > 100:
                return jsonify({
                    "success": False,
                    "message": "Chatbot name is required and must be under 100 characters."
                }), 400

            if not settings["header_text"] or len(settings["header_text"]) > 100:
                return jsonify({
                    "success": False,
                    "message": "Header text is required and must be under 100 characters."
                }), 400

            if len(settings["welcome_message"]) > 500:
                return jsonify({
                    "success": False,
                    "message": "Welcome message must be under 500 characters."
                }), 400

            if not re.fullmatch(r"#[0-9a-fA-F]{6}", settings["primary_color"]):
                return jsonify({
                    "success": False,
                    "message": "Please provide a valid color."
                }), 400

            if settings["theme"] not in ("light", "dark"):
                return jsonify({
                    "success": False,
                    "message": "Invalid theme."
                }), 400

            if settings["font_family"] not in (
                "Arial", "Inter", "Verdana", "Georgia", "Fraunces",
                "Nunito", "Manrope", "Syne", "Space Grotesk"
            ):
                return jsonify({
                    "success": False,
                    "message": "Invalid font."
                }), 400

            if settings["widget_position"] not in ("left", "right"):
                return jsonify({
                    "success": False,
                    "message": "Invalid widget position."
                }), 400

            if settings["widget_size"] not in ("small", "medium", "large"):
                return jsonify({
                    "success": False,
                    "message": "Invalid widget size."
                }), 400

            if settings["launcher_icon"] not in ("chat", "message", "help"):
                return jsonify({
                    "success": False,
                    "message": "Invalid launcher icon."
                }), 400

            if settings["design_id"] not in get_chatbot_designs():
                return jsonify({
                    "success": False,
                    "message": "Invalid chatbot design."
                }), 400

            ChatbotCustomizationModel.save_settings(chatbot_id, settings)

            return jsonify({
                "success": True,
                "message": "Customization settings saved successfully."
            }), 200

        except Exception:
            current_app.logger.exception(
                "Could not save chatbot customization settings."
            )
            return jsonify({
                "success": False,
                "message": "Could not save customization settings."
            }), 500
