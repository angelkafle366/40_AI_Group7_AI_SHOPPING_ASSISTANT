import re
from app.controllers.interactioncontroller import InteractionController
from app.controllers.recommendationcontroller import RecommendationController
from app.models.categorymodel import CategoryModel
from app.models.intentmodel import IntentModel
from app.models.productmodel import ProductModel
from app.service.llm_service import LLMService


class ChatbotController:

    @staticmethod
    def process_message(
        message,
        last_product=None,
        shopper_id=None,
        preferences=None,
        language="en",
        pending_budget=False,
        conversation_history=None,
        knowledge_context=None,
        products=None,
        chatbot_name="KINZO",
        business_type="general business"
    ):
        text = message.lower().strip()

        use_shared_catalog = products is None

        catalog = (
            ProductModel.get_all_products()
            if use_shared_catalog
            else products
        )

        if pending_budget:
            intent = "filter"

        elif text in [
            "hi", "hello", "hey",
            "good morning", "good afternoon", "good evening"
        ] or text.startswith((
            "hi ", "hello ", "hey ",
            "good morning ", "good afternoon ", "good evening "
        )):
            intent = "greeting"

        else:
            intent = LLMService.detect_intent(
                message,
                last_product=last_product
            )

        if intent is None:
            intent = IntentModel.detect_intent(message, last_product)

        text = message.lower()

        # US-11: Remember shopper preferences
        preferences = preferences or []

        all_features = {
            feature.lower()
            for item in catalog
            for feature in item.get("features", [])
        }

        for feature in all_features:
            if feature in text and feature not in preferences:
                preferences.append(feature)

        # Identify the specific product mentioned
        all_products = catalog

        matched_products = [
            item for item in all_products
            if item["name"].lower() in text
            or any(
                keyword.lower() in text
                for keyword in item.get("keywords", [])
            )
        ]

        product = matched_products[0] if matched_products else None

        if product:
            last_product = product["name"]

            # US-08: Record shopper product interaction
            InteractionController.record_interaction(
                shopper_id,
                product["id"],
                "view"
            )

        elif last_product:
            product = next(
                (
                    item for item in catalog
                    if item["name"].lower() == last_product.lower()
                ),
                None
            )

            # US-22: Remember the previous product in conversation
            if product:
                last_product = product["name"]

        response = ""
        product_details = None
        alternatives = []
        alternative_names = ""


        if intent == "greeting":
            response = f"Hello! I'm {chatbot_name}. How can I help you today?"

        elif intent == "support":
            response = (
                "Of course! I'm here to help. "
                "Please describe the issue you're experiencing "
                "so I can assist you."
            )

        elif intent == "recommendation_explanation":

            if product:
                explanation = RecommendationController.explain_recommendation(
                    product["id"],
                    preferences
                )

                response = explanation

            else:
                response = (
                    "Which recommended product would you like me to explain?"
                )

        elif intent == "price":

            if product:
                response = (
                    f"The price of {product['name']} is "
                    f"NPR {product['price']}."
                )

                last_product = product["name"]

            else:
                response = "Which product's price would you like to know?"

        elif intent == "recommendation":

            products = [
                product for product in catalog
                if product["stock"] > 0
            ]

            if preferences:
                matched_products = [
                    product for product in products
                    if all(
                        preference in [
                            feature.lower()
                            for feature in product.get("features", [])
                        ]
                        for preference in preferences
                    )
                ]

                if matched_products:
                    recommendations = ", ".join(
                        f'{product["name"]} (NPR {product["price"]})'
                        for product in matched_products
                    )

                    response = (
                        f"Based on your preferences, I recommend: "
                        f"{recommendations}."
                    )

                else:
                    response = (
                        "Sorry! I couldn't find any available products "
                        "matching your preferences."
                    )

            elif products:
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

            if use_shared_catalog:
                products = ProductModel.search_products(message)
            else:
                products = [
                    item for item in catalog
                    if item["name"].lower() in text
                    or any(
                        keyword.lower() in text
                        for keyword in item.get("keywords", [])
                    )
                ]

            available_products = [
                item for item in products
                if item["stock"] > 0
            ]

            if available_products:
                recommendations = ", ".join(
                    f'{item["name"]} (NPR {item["price"]})'
                    for item in available_products
                )

                response = (
                    f"I found these products for you: "
                    f"{recommendations}."
                )

            elif products:
                response = (
                    "I found matching products, but they are "
                    "currently out of stock."
                )

            else:
                response = (
                    "Sorry! I couldn't find any matching products. "
                    "Would you like to explore another category?"
                )

        elif intent == "comparison":

            products = [
                item for item in catalog
                if item["name"].lower() in text
            ]

            if len(products) >= 2:
                first = products[0]
                second = products[1]

                response = (
                    f"Here's the comparison:\n"
                    f"{first['name']}: NPR {first['price']}, "
                    f"Stock: {first['stock']}.\n"
                    f"{second['name']}: NPR {second['price']}, "
                    f"Stock: {second['stock']}."
                )

            elif len(products) == 1:
                response = (
                    f"I found {products[0]['name']}. "
                    "Which other product would you like to compare it with?"
                )

            else:
                response = (
                    "Which two products would you like me to compare?"
                )

        elif intent == "filter":

            products = catalog.copy()
            filtered_products = products.copy()

            # Extract price amounts from the message
            amounts = [
                int(amount.replace(",", ""))
                for amount in re.findall(r"\d[\d,]*", text)
            ]

            # Handle customer's budget reply
            if pending_budget and not amounts:
                response = "Please enter your maximum budget in NPR."
                pending_budget = True

            else:

                # Filter by customer's budget reply
                if pending_budget and amounts:
                    maximum = amounts[0]

                    filtered_products = [
                        item for item in filtered_products
                        if item["price"] <= maximum
                    ]

                    pending_budget = False

                # Filter by price range
                elif "between" in text and len(amounts) >= 2:
                    minimum = min(amounts)
                    maximum = max(amounts)

                    filtered_products = [
                        item for item in filtered_products
                        if minimum <= item["price"] <= maximum
                    ]

                # Filter by maximum price
                elif any(phrase in text for phrase in [
                    "under", "below", "less than", "cheaper than"
                ]) and amounts:

                    maximum = amounts[0]

                    filtered_products = [
                        item for item in filtered_products
                        if item["price"] < maximum
                    ]

                # Filter by minimum price
                elif any(phrase in text for phrase in [
                    "over", "above", "more than"
                ]) and amounts:

                    minimum = amounts[0]

                    filtered_products = [
                        item for item in filtered_products
                        if item["price"] > minimum
                    ]

                # Filter by budget mentioned in the message
                elif any(phrase in text for phrase in [
                    "budget", "in my budget",
                    "maximum price", "max price", "within"
                ]) and amounts:

                    maximum = amounts[0]

                    filtered_products = [
                        item for item in filtered_products
                        if item["price"] <= maximum
                    ]

                # Filter by stock availability
                if any(phrase in text for phrase in [
                    "in stock",
                    "in-stock",
                    "available products",
                    "available items",
                    "show available products",
                    "show me available products",
                    "show only available products",
                    "show me in-stock products",
                    "show me in stock products"
                ]):
                    filtered_products = [
                        item for item in filtered_products
                        if item["stock"] > 0
                    ]

                # Ask for maximum budget
                if any(phrase in text for phrase in [
                    "budget", "maximum price",
                    "max price", "within",
                    "affordable", "cheap",
                    "inexpensive", "budget-friendly"
                ]) and not amounts:

                    response = "What is your maximum budget or price in NPR?"
                    pending_budget = True

                elif filtered_products:
                    recommendations = ", ".join(
                        f'{item["name"]} (NPR {item["price"]})'
                        for item in filtered_products
                    )

                    response = (
                        f"Here are the products matching your filters: "
                        f"{recommendations}."
                    )

                    pending_budget = False

                elif not amounts and not any(
                    phrase in text for phrase in [
                        "in stock",
                        "in-stock",
                        "available products",
                        "available items",
                        "show available products",
                        "show me available products",
                        "show only available products",
                        "show me in-stock products",
                        "show me in stock products"
                    ]
                ):
                    response = "Please provide a price range or stock filter."

                else:
                    response = (
                        "Sorry! I couldn't find any products within your "
                        "selected budget or filters."
                    )

                    pending_budget = False

        # US-19: Recommend Alternative Products
        elif intent == "alternative":

            if product:
                alternatives = (
                    RecommendationController.recommend_similar_products(
                        product["id"]
                    )
                )

                if alternatives:
                    alternative_names = ", ".join(
                        f"{item['name']} (NPR {item['price']})"
                        for item in alternatives
                    )

                    response = (
                        f"Here are some available alternatives to "
                        f"{product['name']}: {alternative_names}."
                    )

                else:
                    response = (
                        f"Sorry! I couldn't find available alternatives "
                        f"to {product['name']}."
                    )

            else:
                response = (
                    "Which product would you like me to find alternatives for?"
                )

        # US-18: Restock notification request
        elif intent == "restock_notification":

            if product:
                if product["stock"] > 0:
                    response = (
                        f"{product['name']} is already in stock! "
                        f"{product['stock']} units are available."
                    )
                else:
                    response = (
                        f"Sorry! {product['name']} is currently "
                        "out of stock. You can subscribe to a "
                        "restock notification."
                    )

                product_details = {
                    "id": product["id"],
                    "name": product["name"],
                    "price": product["price"],
                    "stock": product["stock"]
                }

                last_product = product["name"]

            else:
                response = "Which product would you like a restock notification for?"

        elif intent == "availability":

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

                last_product = product["name"]

                product_details = {
                    "id": product["id"],
                    "name": product["name"],
                    "price": product["price"],
                    "stock": product["stock"]
                }

            else:
                response = "Which product would you like me to check?"
                product_details = None

        elif intent == "product_info":

            if product:
                response = (
                    f"Sure! Here's more about {product['name']}:\n"
                    f"{product['description']} "
                    f"It costs NPR {product['price']}. "
                    f"Its features include "
                    f"{', '.join(product.get('features', []))}. "
                    f"It is currently "
                    f"{'in stock' if product['stock'] > 0 else 'out of stock'}."
                )

                last_product = product["name"]

            else:
                response = (
                    "Which product would you like to know more about?"
                )

        elif intent == "features":

            if product:
                features = ", ".join(product.get("features", []))

                response = (
                    f"The features of {product['name']} are: {features}."
                )

                last_product = product["name"]

            else:
                response = "Which product's features would you like to know?"

        elif intent == "category":

            categories = (
                [
                    "Fashion",
                    "Electronics",
                    "Beauty",
                    "Home & Living",
                    "Sports"
                ]
                if use_shared_catalog
                else list(dict.fromkeys(
                    item["category"]
                    for item in catalog
                    if item.get("category")
                ))
            )

            category = next(
                (item for item in categories if item.lower() in text),
                None
            )

            if category:
                if use_shared_catalog:
                    products = CategoryModel.get_products_by_category(
                        category
                    )
                else:
                    products = [
                        item for item in catalog
                        if item.get("category", "").lower()
                        == category.lower()
                    ]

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

        # AI integration using Ollama for unknown intents
        if intent == "unknown":
            ai_response = LLMService.generate_response(
                message,
                last_product=last_product,
                conversation_history=conversation_history,
                knowledge_context=knowledge_context,
                chatbot_name=chatbot_name,
                business_type=business_type
            )

            if ai_response:
                response = ai_response

        return {
            "message": message,
            "intent": intent,
            "response": response,
            "product": product_details,
            "last_product": last_product,
            "preferences": preferences,
            "pending_budget": pending_budget
        }
       
