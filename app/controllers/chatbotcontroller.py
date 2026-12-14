from app.models.categorymodel import CategoryModel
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

        elif intent == "recommendation":

            products = [
                product for product in ProductModel.get_all_products()
                if product["stock"] > 0
            ]

            if products:
                recommendations = ", ".join(
                    f'{product["name"]} (NPR {product["price"]})'
                    for product in products
                )

                response = (
                    f"Here are my recommendations: {recommendations}."
                )
            else:
                response = "Sorry! No products are currently available."
        
        elif intent == "search":

            product = next(
                (item for item in ProductModel.get_all_products()
                 if item["name"].lower() in text),
                None
            )

            if product:
                response = (
                    f"I found {product['name']}! "
                    f"Price: NPR {product['price']}."
                )
            else:
                response = (
                    "I couldn't find that product. "
                    "Would you like to explore our available categories?"
                )
        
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

            categories = ["Fashion", "Electronics", "Beauty", "Home", "Sports"]

            category = next(
                (item for item in categories if item.lower() in text),
                None
            )

            if category:
                products = CategoryModel.get_products_by_category(category)

                if products:
                    product_names = ", ".join(
                        product["name"] for product in products
                    )
                    response = f"Products in {category}: {product_names}."
                else:
                    response = f"Sorry! There are currently no products in {category}."

            else:
                response = "Which product category are you interested in?"

        else:
            response = (
                "Of course! What kind of product are you looking for? "
                "I can help you explore our available categories."
            )
            
        return {
            "message": message,
            "intent": intent,
            "response": response
        }