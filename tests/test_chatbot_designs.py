import unittest
from unittest.mock import patch

from flask import Flask

from app.controllers.chatbotcustomizationcontroller import (
    ChatbotCustomizationController,
)
from app.controllers.publicchatcontroller import PublicChatController
from app.models.chatbotcustomizationmodel import ChatbotCustomizationModel
from app.routes.publicchatroutes import public_chat_bp


class ChatbotDesignSelectionTests(unittest.TestCase):

    @patch(
        "app.controllers.publicchatcontroller.PublicChatModel."
        "get_published_chatbot"
    )
    def test_public_token_configuration_returns_selected_design(self, get_bot):
        get_bot.return_value = {
            "bot_name": "Pearl",
            "welcome_message": "Welcome to Pearl Dental.",
            "primary_color": "#1677b8",
            "theme": "light",
            "widget_position": "right",
            "design_id": "dental",
        }

        result, status = PublicChatController.embed_config("public-token")

        self.assertEqual(status, 200)
        self.assertEqual(result["design"]["id"], "dental")
        self.assertEqual(result["design"]["launcher"], "character")
        self.assertEqual(result["design"]["primary"], "#1677b8")
        self.assertEqual(result["bot_name"], "Pearl")

    @patch(
        "app.controllers.chatbotcustomizationcontroller."
        "ChatbotCustomizationModel.save_settings"
    )
    @patch(
        "app.controllers.chatbotcustomizationcontroller."
        "ChatbotCustomizationModel.has_access",
        return_value=True,
    )
    def test_save_customization_persists_selected_design(
        self,
        _has_access,
        save_settings,
    ):
        app = Flask(__name__)
        settings_payload = {
            "bot_name": "Pearl",
            "header_text": "Pearl",
            "welcome_message": "Welcome.",
            "primary_color": "#1677b8",
            "theme": "light",
            "font_family": "Arial",
            "widget_position": "right",
            "widget_size": "medium",
            "launcher_icon": "chat",
            "design_id": "dental",
        }

        with app.test_request_context(
            "/api/chatbots/12/customization",
            method="PUT",
            json=settings_payload,
        ):
            _, status = ChatbotCustomizationController.save_customization(
                user_id=3,
                chatbot_id=12,
            )

        self.assertEqual(status, 200)
        self.assertEqual(save_settings.call_args.args[1]["design_id"], "dental")

    @patch(
        "app.routes.publicchatroutes.PublicChatController.embed_config",
        return_value=(
            {"success": True, "design": {"id": "dental"}},
            200,
        ),
    )
    def test_public_embed_config_allows_external_read(self, _embed_config):
        app = Flask(__name__)
        app.register_blueprint(public_chat_bp)

        response = app.test_client().get("/api/public/public-token/config")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], "*")
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(response.get_json()["design"]["id"], "dental")

    @patch("app.models.chatbotcustomizationmodel.get_db_connection")
    def test_settings_model_writes_design_id(self, get_connection):
        class Cursor:
            def __init__(self):
                self.query = ""
                self.params = ()

            def execute(self, query, params):
                self.query = query
                self.params = params

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

        class Connection:
            def __init__(self):
                self.cursor_instance = Cursor()
                self.committed = False

            def cursor(self):
                return self.cursor_instance

            def commit(self):
                self.committed = True

            def rollback(self):
                raise AssertionError("Unexpected database rollback.")

            def close(self):
                pass

        connection = Connection()
        get_connection.return_value = connection
        ChatbotCustomizationModel.save_settings(
            12,
            {
                "bot_name": "Pearl",
                "header_text": "Pearl",
                "welcome_message": "Welcome.",
                "primary_color": "#1677b8",
                "theme": "light",
                "font_family": "Arial",
                "widget_position": "right",
                "widget_size": "medium",
                "launcher_icon": "chat",
                "design_id": "dental",
            },
        )

        self.assertIn("design_id", connection.cursor_instance.query)
        self.assertEqual(connection.cursor_instance.params[-1], "dental")
        self.assertTrue(connection.committed)


if __name__ == "__main__":
    unittest.main()
