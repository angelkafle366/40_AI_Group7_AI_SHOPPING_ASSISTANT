from app.models.intentmodel import IntentModel
from app.models.productmodel import ProductModel


class ChatbotController:

    @staticmethod
    def process_message(message):

        if not message or not message.strip():
            return None

        intent = IntentModel.detect_intent(message)
        text = message.lower()

        response = ""

        if intent == "greeting":
            response = "Hello! Welcome to KINZO. How can I help you shop today?"

        elif intent == "availability":

            product = next(
                (item for item in ProductModel.get_all_products()
                 if item["name"].lower() in text),
                None
            )

            if product:
                if product["stock"] > 0:
                    response = (
                        f"{product['name']} is In Stock. "
                        f"{product['stock']} units are available."
                    )
                else:
                    response = (
                        f"Sorry! {product['name']} is currently Out of Stock."
                    )
            else:
                response = "Which product would you like me to check?"

        elif intent == "features":

            product = next(
                (item for item in ProductModel.get_all_products()
                if item["name"].lower() in text),
                None
            )

            if product:
                features = ", ".join(product.get("features", []))

                response = (
                    f"The features of {product['name']} are: {features}."
                )
        
            else:
                response = "Which product's features would you like to know?"

        elif intent == "category":
            response = "Which product category are you interested in?"

        else:
            response = (
                "I'm not sure I understood. "
                "Could you tell me more about what you're looking for?"
            )

        return {
            "message": message,
            "intent": intent,
            "response": response
        }