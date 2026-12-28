from app.models.publicchatmodel import PublicChatModel
from app.service.chatbotdesigns import get_public_chatbot_design
from app.service.publicchatservice import PublicChatService


class PublicChatController:

    @staticmethod
    def embed_config(token):
        chatbot = PublicChatModel.get_published_chatbot(token)
        if not chatbot:
            return {
                "success": False,
                "message": "Published chatbot not found."
            }, 404

        design = get_public_chatbot_design(chatbot)

        return {
            "success": True,
            "bot_name": chatbot.get("bot_name") or design["name"],
            "welcome_message": (
                chatbot.get("welcome_message") or design["welcome"]
            ),
            "widget_position": chatbot.get("widget_position", "right"),
            "design": design
        }, 200

    @staticmethod
    def chat(token, data):
        return PublicChatService.process_message(token, data)

    @staticmethod
    def get_history(token, conversation_id):
        return PublicChatService.get_conversation_history(
            token,
            conversation_id
        )
