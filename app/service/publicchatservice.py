import re
import secrets
import textwrap

from app.controllers.chatbotcontroller import ChatbotController
from app.models.publicchatmodel import PublicChatModel
from app.service.chatbotdesigns import get_chatbot_design

class PublicChatService:
    MAX_MESSAGE_LENGTH = 2000
    CONVERSATION_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{43}$")

    @staticmethod
    def _retrieve_context(message, documents):
        query_terms = set(re.findall(r"\w+", message.casefold()))
        if not query_terms:
            return ""

        candidates = []
        seen = set()

        for document in documents:
            for paragraph in re.split(r"\n+", document):
                paragraph = " ".join(paragraph.split())
                if not paragraph:
                    continue

                for passage in textwrap.wrap(
                    paragraph,
                    width=1000,
                    break_long_words=True,
                    break_on_hyphens=False
                ):
                    terms = set(re.findall(r"\w+", passage.casefold()))
                    overlap = len(query_terms.intersection(terms))
                    if overlap and passage not in seen:
                        seen.add(passage)
                        score = overlap / (len(terms) ** 0.5)
                        candidates.append((score, passage))

        candidates.sort(key=lambda item: item[0], reverse=True)
        return "\n".join(
            f"- {passage}" for _, passage in candidates[:3]
        )

    @staticmethod
    def process_message(token, data):
        chatbot = PublicChatModel.get_published_chatbot(token)

        if not chatbot:
            return {
                "success": False,
                "message": "Chatbot not found."
            }, 404

        if not isinstance(data, dict):
            return {
                "success": False,
                "message": "Invalid request data."
            }, 400

        message = data.get("message")
        if not isinstance(message, str) or not message.strip():
            return {
                "success": False,
                "message": "Message is required."
            }, 400

        message = message.strip()
        if len(message) > PublicChatService.MAX_MESSAGE_LENGTH:
            return {
                "success": False,
                "message": "Message cannot exceed 2000 characters."
            }, 400

        visitor_id = data.get("conversation_id")
        if visitor_id is None:
            visitor_id = secrets.token_urlsafe(32)
            conversation_id = PublicChatModel.create_conversation(
                chatbot["chatbot_id"],
                visitor_id
            )
        elif (
            not isinstance(visitor_id, str)
            or not PublicChatService.CONVERSATION_ID_PATTERN.fullmatch(
                visitor_id
            )
        ):
            return {
                "success": False,
                "message": "Invalid conversation ID."
            }, 400
        else:
            conversation = PublicChatModel.get_conversation(visitor_id)
            if (
                not conversation
                or conversation["chatbot_id"] != chatbot["chatbot_id"]
            ):
                return {
                    "success": False,
                    "message": "Conversation not found."
                }, 404
            conversation_id = conversation["conversation_id"]

        history = PublicChatModel.get_history(conversation_id)
        knowledge_content = PublicChatModel.get_knowledge_content(
            chatbot["chatbot_id"],
            chatbot["business_id"]
        )
        knowledge_context = PublicChatService._retrieve_context(
            message,
            knowledge_content
        )

        language = data.get("language", "en")
        if language not in ("en", "ne"):
            language = "en"

        design = get_chatbot_design(chatbot.get("design_id", "general"))

        business_type = chatbot.get("business_type") or "general business"
        business_description = chatbot.get("business_description") or ""

        business_profile = (
            f"Business name: {chatbot.get('business_name', '')}\n"
            f"Business type: {business_type}\n"
            f"Business description: {business_description}"
        )

        if knowledge_context:
            knowledge_context = (
                business_profile
                + "\n\nUploaded business knowledge:\n"
                + knowledge_context
            )
        else:
            knowledge_context = business_profile
        
        result = ChatbotController.process_message(
            message,
            shopper_id=visitor_id,
            language=language,
            conversation_history=history,
            knowledge_context=knowledge_context,
            products=[],
            chatbot_name=chatbot.get("bot_name") or design.get("name", "KINZO Assistant"),
            business_type=business_type
        )

        if result is None:
            return {
                "success": False,
                "message": "Message is required."
            }, 400

        PublicChatModel.save_exchange(
            conversation_id,
            message,
            result["response"]
        )

        result.pop("last_product", None)
        result.pop("preferences", None)
        result["success"] = True
        result["conversation_id"] = visitor_id
        return result, 200

    @staticmethod
    def get_conversation_history(token, visitor_id):
        chatbot = PublicChatModel.get_published_chatbot(token)

        if not chatbot:
            return {
                "success": False,
                "message": "Chatbot not found."
            }, 404

        if (
            not isinstance(visitor_id, str)
            or not PublicChatService.CONVERSATION_ID_PATTERN.fullmatch(
                visitor_id
            )
        ):
            return {
                "success": False,
                "message": "Conversation not found."
            }, 404

        conversation = PublicChatModel.get_conversation(visitor_id)
        if (
            not conversation
            or conversation["chatbot_id"] != chatbot["chatbot_id"]
        ):
            return {
                "success": False,
                "message": "Conversation not found."
            }, 404

        history = PublicChatModel.get_conversation_messages(
            conversation["conversation_id"]
        )
        return {
            "success": True,
            "conversation_id": visitor_id,
            "messages": history
        }, 200
