import re
from app.controllers.interactioncontroller import InteractionController
from app.controllers.recommendationcontroller import RecommendationController
from app.models.categorymodel import CategoryModel
from app.models.intentmodel import IntentModel
from app.models.productmodel import ProductModel


class ChatbotController:

    @staticmethod
    def process_message(message, last_product=None, shopper_id=None, preferences=None, language="en"):

        if not message or not message.strip():
            return None

        intent = IntentModel.detect_intent(message, last_product)
        text = message.lower()

        # US-11: Remember shopper preferences
        preferences = preferences or []

        all_features = {
            feature.lower()
            for item in ProductModel.get_all_products()
            for feature in item.get("features", [])
        }

        for feature in all_features:
            if feature in text and feature not in preferences:
                preferences.append(feature)

        # Identify the specific product mentioned
        all_products = ProductModel.get_all_products()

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
                    item for item in ProductModel.get_all_products()
                    if item["name"].lower() == last_product.lower()
                ),
                None
            )

            # US-22: Remember the previous product in conversation
            if product:
                last_product = product["name"]

        response = ""

        # US-25: Nepali language responses
        nepali_responses = {
            "greeting": "नमस्ते! KINZO मा स्वागत छ। म तपाईंलाई किनमेलमा कसरी मद्दत गर्न सक्छु?",
            "support": "अवश्य! तपाईंलाई के समस्या परेको छ? कृपया बताउनुहोस्।",
            "price": "यस उत्पादनको मूल्य NPR हो।",
            "availability": "माफ गर्नुहोस्! कृपया उत्पादनको उपलब्धता जाँच गर्नुहोस्।",
            "product_info": "यहाँ उत्पादनको थप जानकारी छ।",
            "features": "यस उत्पादनका विशेषताहरू यहाँ छन्।",
            "recommendation": "तपाईंका लागि उपलब्ध उत्पादनहरू यी हुन्।",
            "search": "मैले तपाईंका लागि यी उत्पादनहरू फेला पारेँ।",
            "comparison": "यहाँ उत्पादनहरूको तुलना छ।",
            "filter": "तपाईंको छनोटअनुसारका उत्पादनहरू यी हुन्।",
            "category": "कृपया आफूलाई मनपर्ने उत्पादनको श्रेणी छान्नुहोस्।"
        }

        if intent == "greeting":
            response = "Hello! Welcome to KINZO. How can I help you shop today?"

        elif intent == "support":
            response = (
                "Of course! I'm here to help. "
                "Please describe the issue you're experiencing "
                "so I can assist you."
            )

                # US-19: Recommend alternative products
        elif intent == "alternative":

            if product:
                alternatives = [
                    item for item in ProductModel.get_all_products()
                    if item["id"] != product["id"]
                    and item["stock"] > 0
                    and item.get("category") == product.get("category")
                ]

                if alternatives:
                    recommendations = ", ".join(
                        f'{item["name"]} (NPR {item["price"]})'
                        for item in alternatives
                    )

                    response = (
                        f"Here are some available alternatives to "
                        f"{product['name']}: {recommendations}."
                    )
                else:
                    response = (
                        "Sorry! I couldn't find any available "
                        "alternative products in this category."
                    )

            else:
                response = (
                    "Which product would you like me to find "
                    "alternatives for?"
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
                product for product in ProductModel.get_all_products()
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

            products = ProductModel.search_products(message)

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
                item for item in ProductModel.get_all_products()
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

            products = ProductModel.get_all_products()
            filtered_products = products.copy()

            # Extract price amounts from the message
            amounts = [
                int(amount.replace(",", ""))
                for amount in re.findall(r"\d[\d,]*", text)
            ]

            # Filter by price range
            if "between" in text and len(amounts) >= 2:
                minimum = min(amounts)
                maximum = max(amounts)

                filtered_products = [
                    item for item in filtered_products
                    if minimum <= item["price"] <= maximum
                ]

            elif any(phrase in text for phrase in [
                "under", "below", "less than", "cheaper than"
            ]) and amounts:

                maximum = amounts[0]

                filtered_products = [
                    item for item in filtered_products
                    if item["price"] < maximum
                ]

            elif any(word in text for word in [
                "over", "above", "more than"
            ]) and amounts:

                minimum = amounts[0]

                filtered_products = [
                    item for item in filtered_products
                    if item["price"] > minimum
                ]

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
                "available items"
            ]):
                filtered_products = [
                    item for item in filtered_products
                    if item["stock"] > 0
                ]

           # Prepare response
            if any(phrase in text for phrase in [
                "budget", "maximum price",
                "max price", "within"
            ]) and not amounts:

                response = "What is your maximum budget or price in NPR?"
            elif filtered_products:
                recommendations = ", ".join(
                    f'{item["name"]} (NPR {item["price"]})'
                    for item in filtered_products
                )

                response = (
                    f"Here are the products matching your filters: "
                    f"{recommendations}."
                )

            elif not amounts and not any(
                phrase in text for phrase in [
                    "in stock", "in-stock",
                    "available products", "available items"
                ]
            ):
                response = "Please provide a price range or stock filter."

            else:
                response = "Sorry! No products match your selected filters."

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

            else:
                response = "Which product would you like me to check?"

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

            categories = ["Fashion", "Electronics", "Beauty", "Home & Living", "Sports"]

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

       # US-25: Apply selected language
        if language == "ne":

            if intent == "price" and product:
                response = (
                    f"{product['name']} को मूल्य "
                    f"NPR {product['price']} हो।"
                )

            elif intent == "availability" and product:
                if product["stock"] > 0:
                    response = (
                        f"{product['name']} उपलब्ध छ। "
                        f"स्टकमा {product['stock']} वटा छन्।"
                    )

                else:
                    response = (
                        f"माफ गर्नुहोस्! {product['name']} "
                        "हाल स्टकमा उपलब्ध छैन।"
                    )

            elif intent == "alternative":
                if product:
                    response = (
                        f"माफ गर्नुहोस्! {product['name']} का "
                        "विकल्पहरू खोज्न म मद्दत गर्न सक्छु।"
                    )
                else:
                    response = (
                        "कुन उत्पादनको विकल्प खोज्न चाहनुहुन्छ?"
                    )

            elif intent == "features" and product:
                features = ", ".join(product.get("features", []))
                response = (
                    f"{product['name']} का विशेषताहरू: {features} हुन्।"
                )

            elif intent == "product_info" and product:
                response = (
                    f"{product['name']}: {product['description']} "
                    f"मूल्य NPR {product['price']} हो।"
                )

            else:
                response = nepali_responses.get(intent, response)

        return {
            "message": message,
            "intent": intent,
            "response": response,
            "last_product": last_product,
            "preferences": preferences
        }