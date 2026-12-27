import sys
import types
import unittest
from unittest.mock import patch


config_stub = types.ModuleType("config")
config_stub.SECRET_KEY = "test"
sys.modules.setdefault("config", config_stub)

from app import create_app
from app.service.llm_service import LLMService
from app.service.publicchatservice import PublicChatService


class LLMServiceTests(unittest.TestCase):

    @patch("app.service.llm_service.ollama.chat")
    def test_generate_response_uses_chat_history_and_knowledge(self, chat):
        chat.return_value = {
            "message": {"content": "The warranty lasts two years."}
        }

        response = LLMService.generate_response(
            "How long is the warranty?",
            conversation_history=[
                {"sender": "user", "message_text": "Tell me about the item."},
                {"sender": "bot", "message_text": "Which item?"},
            ],
            knowledge_context="- Warranty coverage lasts two years."
        )

        self.assertEqual(response, "The warranty lasts two years.")
        messages = chat.call_args.kwargs["messages"]
        self.assertEqual(messages[1]["role"], "user")
        self.assertEqual(messages[2]["role"], "assistant")
        self.assertIn("Warranty coverage lasts two years.", messages[0]["content"])


class PublicChatServiceTests(unittest.TestCase):

    @patch("app.service.publicchatservice.PublicChatModel")
    def test_unpublished_or_unknown_token_returns_404(self, model):
        model.get_published_chatbot.return_value = None

        result, status = PublicChatService.process_message(
            "bad-token",
            {"message": "hello"}
        )

        self.assertEqual(status, 404)
        self.assertFalse(result["success"])

    @patch("app.service.publicchatservice.ChatbotController.process_message")
    @patch("app.service.publicchatservice.PublicChatModel")
    def test_new_chat_gets_server_generated_id_and_history_context(
        self,
        model,
        process_message
    ):
        model.get_published_chatbot.return_value = {
            "chatbot_id": 8,
            "business_id": 12
        }
        model.create_conversation.return_value = 41
        model.get_history.return_value = [
            {"sender": "user", "message_text": "Earlier question"}
        ]
        model.get_knowledge_content.return_value = [
            "Warranty coverage lasts two years."
        ]
        process_message.return_value = {
            "message": "What is the warranty?",
            "intent": "unknown",
            "response": "It lasts two years.",
            "last_product": None,
            "preferences": []
        }

        result, status = PublicChatService.process_message(
            "published-token",
            {"message": "What is the warranty?"}
        )

        self.assertEqual(status, 200)
        self.assertTrue(PublicChatService.CONVERSATION_ID_PATTERN.fullmatch(
            result["conversation_id"]
        ))
        model.create_conversation.assert_called_once_with(
            8,
            result["conversation_id"]
        )
        model.get_knowledge_content.assert_called_once_with(8, 12)
        process_message.assert_called_once()
        self.assertTrue(process_message.call_args.kwargs["knowledge_context"])
        self.assertEqual(
            process_message.call_args.kwargs["conversation_history"],
            model.get_history.return_value
        )
        model.save_exchange.assert_called_once_with(
            41,
            "What is the warranty?",
            "It lasts two years."
        )

    @patch("app.service.publicchatservice.PublicChatModel")
    def test_conversation_from_another_chatbot_returns_404(self, model):
        model.get_published_chatbot.return_value = {
            "chatbot_id": 8,
            "business_id": 12
        }
        model.get_conversation.return_value = {
            "conversation_id": 41,
            "chatbot_id": 9
        }
        visitor_id = "A" * 43

        result, status = PublicChatService.process_message(
            "published-token",
            {
                "message": "hello",
                "conversation_id": visitor_id
            }
        )

        self.assertEqual(status, 404)
        self.assertEqual(result["message"], "Conversation not found.")
        model.get_history.assert_not_called()

    def test_message_length_is_capped(self):
        with patch(
            "app.service.publicchatservice.PublicChatModel.get_published_chatbot",
            return_value={"chatbot_id": 8, "business_id": 12}
        ):
            result, status = PublicChatService.process_message(
                "published-token",
                {"message": "x" * 2001}
            )

        self.assertEqual(status, 400)
        self.assertIn("2000", result["message"])


class PublicChatRouteTests(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    @patch("app.routes.publicchatroutes.PublicChatController.chat")
    def test_rate_limit_returns_json_429(self, chat):
        chat.return_value = ({"success": True}, 200)

        for _ in range(20):
            response = self.client.post(
                "/api/public/token/chat",
                json={"message": "hello"}
            )
            self.assertEqual(response.status_code, 200)

        response = self.client.post(
            "/api/public/token/chat",
            json={"message": "hello"}
        )

        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.get_json()["success"], False)
        self.assertEqual(response.get_json()["error"], "rate_limit_exceeded")


class PublicWidgetRouteTests(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    @patch("app.routes.kinzoroutes.PublicChatModel.get_published_chatbot")
    def test_published_widget_can_be_framed(self, get_chatbot):
        get_chatbot.return_value = {"chatbot_id": 1, "business_id": 2}

        response = self.client.get("/widget/published-token")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("X-Frame-Options", response.headers)
        self.assertEqual(
            response.headers["Content-Security-Policy"],
            "frame-ancestors *"
        )
        self.assertIn(b"public-widget.js", response.data)

    @patch("app.routes.kinzoroutes.PublicChatModel.get_published_chatbot")
    def test_unpublished_widget_is_404_and_not_frameable(self, get_chatbot):
        get_chatbot.return_value = None

        response = self.client.get("/widget/unpublished-token")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")
        self.assertEqual(
            response.headers["Content-Security-Policy"],
            "frame-ancestors 'none'"
        )

    def test_non_widget_pages_cannot_be_framed(self):
        response = self.client.get("/login")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")
        self.assertEqual(
            response.headers["Content-Security-Policy"],
            "frame-ancestors 'none'"
        )

    def test_widget_script_uses_text_content_not_inner_html(self):
        response = self.client.get("/static/js/public-widget.js")
        script = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("textContent", script)
        self.assertNotIn("innerHTML", script)
        response.close()
