
from app.models.chatbotpublishingmodel import ChatbotPublishingModel


class ChatbotPublishingController:

    @staticmethod
    def get_publish_details(user_id, chatbot_id):
        chatbot = ChatbotPublishingModel.get_publish_details(
            user_id, chatbot_id
        )

        if not chatbot:
            return {
                "success": False,
                "message": "Chatbot not found."
            }, 404

        return {
            "success": True,
            "chatbot": {
                "chatbot_id": chatbot["chatbot_id"],
                "chatbot_name": chatbot["chatbot_name"],
                "is_published": bool(chatbot["is_published"]),
                "public_token": chatbot["public_token"]
            }
        }, 200

    @staticmethod
    def publish_chatbot(user_id, chatbot_id):
        result = ChatbotPublishingModel.publish_chatbot(
            user_id, chatbot_id
        )

        if not result:
            return {
                "success": False,
                "message": "Chatbot not found."
            }, 404

        return {
            "success": True,
            "message": "Chatbot published successfully.",
            "is_published": result["is_published"],
            "public_token": result["public_token"]
        }, 200

    @staticmethod
    def unpublish_chatbot(user_id, chatbot_id):
        result = ChatbotPublishingModel.unpublish_chatbot(
            user_id, chatbot_id
        )

        if not result:
            return {
                "success": False,
                "message": "Chatbot not found or already unpublished."
            }, 404

        return {
            "success": True,
            "message": "Chatbot unpublished successfully.",
            "is_published": False
        }, 200
