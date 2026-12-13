from app.models.intentmodel import IntentModel


class ChatbotController:

    @staticmethod
    def process_message(message):

        if not message or not message.strip():
            return None

        intent = IntentModel.detect_intent(message)

        responses = {
            "greeting": "Hello! Welcome to KINZO. How can I help you shop today?",
            "availability": "Which product would you like me to check?",
            "features": "Which product's features would you like to know?",
            "category": "Which product category are you interested in?",
            "unknown": "I'm not sure I understood. Could you tell me more about what you're looking for?"
        }

        return {
            "message": message,
            "intent": intent,
            "response": responses[intent]
        }