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
        conversation_history=None,
        knowledge_context=None,
        products=None,
        chatbot_name="KINZO",
        business_type="general business"
    ):

        if not message or not message.strip():
            return None

        use_shared_catalog = products is None
        catalog = (
            ProductModel.get_all_products()
            if use_shared_catalog
            else products
        )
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

        # US-25: Nepali language responses
        nepali_responses = {
            "greeting": f"नमस्ते! म {chatbot_name} हुँ। तपाईंलाई कसरी मद्दत गर्न सक्छु?",
            "support": "अवश्य! तपाईंलाई के समस्या परेको छ? कृपया बताउनुहोस्।",
            "price": "कुन उत्पादनको मूल्य जान्न चाहनुहुन्छ?",
            "availability": "कुन उत्पादनको उपलब्धता जाँच गर्न चाहनुहुन्छ?",
            "product_info": "कुन उत्पादनको बारेमा थप जानकारी चाहनुहुन्छ?",
            "features": "कुन उत्पादनका विशेषताहरू जान्न चाहनुहुन्छ?",
            "recommendation": "म तपाईंका लागि उपलब्ध उत्पादनहरू सिफारिस गर्न सक्छु।",
            "search": "म तपाईंका लागि उत्पादन खोज्न सक्छु।",
            "comparison": "कुन दुई उत्पादनको तुलना गर्न चाहनुहुन्छ?",
            "filter": "कृपया आफ्नो मूल्य सीमा वा उपलब्धताको अवस्था बताउनुहोस्।",
            "category": "तपाईं कुन उत्पादन श्रेणी खोज्दै हुनुहुन्छ?",
            "recommendation_explanation": "तपाईं कुन उत्पादनको सिफारिसको कारण जान्न चाहनुहुन्छ?",
            "alternative": "कुन उत्पादनका विकल्पहरू खोज्न चाहनुहुन्छ?",
            "unknown": "माफ गर्नुहोस्, मैले तपाईंको अनुरोध बुझ्न सकिनँ। कृपया अर्को तरिकाले सोध्नुहोस्।"
        }
        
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

        
        # US-25: Apply selected language
        if language == "ne":

            if intent == "greeting":
                response = nepali_responses["greeting"]

            elif intent == "support":
                response = nepali_responses["support"]

            elif intent == "price":
                if product:
                    response = (
                        f"{product['name']} को मूल्य "
                        f"NPR {product['price']} हो।"
                    )
                else:
                    response = nepali_responses["price"]

            elif intent == "restock_notification":
                if product:
                    if product["stock"] > 0:
                        response = (
                            f"{product['name']} पहिले नै स्टकमा उपलब्ध छ।"
                        )
                    else:
                        response = (
                            f"{product['name']} हाल स्टकमा उपलब्ध छैन। "
                            "स्टकमा आएपछि सूचना पाउन सदस्यता लिनुहोस्।"
                        )
                else:
                    response = (
                        "कुन उत्पादनको स्टक सूचना चाहनुहुन्छ?"
                    )

            elif intent == "availability":
                if product:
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
                else:
                    response = nepali_responses["availability"]

            elif intent == "alternative":
                if product and alternatives:
                    response = (
                        f"{product['name']} का उपलब्ध विकल्पहरू: "
                        f"{alternative_names}।"
                    )
                elif product:
                    response = (
                        f"माफ गर्नुहोस्! {product['name']} का "
                        "कुनै उपलब्ध विकल्पहरू फेला परेनन्।"
                    )
                else:
                    response = nepali_responses["alternative"]

            elif intent == "features":
                if product:
                    features = ", ".join(product.get("features", []))
                    response = (
                        f"{product['name']} का विशेषताहरू: "
                        f"{features} हुन्।"
                    )
                else:
                    response = nepali_responses["features"]

            elif intent == "product_info":
                if product:
                    response = (
                        f"{product['name']}: {product['description']} "
                        f"मूल्य NPR {product['price']} हो। "
                        f"विशेषताहरू: "
                        f"{', '.join(product.get('features', []))}।"
                    )
                else:
                    response = nepali_responses["product_info"]

            elif intent == "recommendation":
                available_products = [
                    item for item in catalog
                    if item["stock"] > 0
                ]

                if preferences:
                    available_products = [
                        item for item in available_products
                        if all(
                            preference in [
                                feature.lower()
                                for feature in item.get("features", [])
                            ]
                            for preference in preferences
                        )
                    ]

                if available_products:
                    names = ", ".join(
                        f"{item['name']} (NPR {item['price']})"
                        for item in available_products
                    )
                    response = (
                        f"तपाईंका लागि यी उत्पादनहरू उपलब्ध छन्: {names}।"
                    )
                else:
                    response = (
                        "माफ गर्नुहोस्! मिल्दो उपलब्ध उत्पादन भेटिएन।"
                    )

            elif intent == "search":
                if available_products:
                    names = ", ".join(
                        f"{item['name']} (NPR {item['price']})"
                        for item in available_products
                    )
                    response = (
                        f"मैले तपाईंका लागि यी उत्पादनहरू फेला पारेँ: "
                        f"{names}।"
                    )
                elif products:
                    response = (
                        "मिल्दो उत्पादन फेला पर्यो, तर हाल स्टकमा छैन।"
                    )
                else:
                    response = (
                        "माफ गर्नुहोस्! मिल्दो उत्पादन फेला परेन।"
                    )

            elif intent == "comparison":
                if len(products) >= 2:
                    first = products[0]
                    second = products[1]
                    response = (
                        f"उत्पादनहरूको तुलना:\n"
                        f"{first['name']}: NPR {first['price']}, "
                        f"स्टक: {first['stock']}।\n"
                        f"{second['name']}: NPR {second['price']}, "
                        f"स्टक: {second['stock']}।"
                    )
                else:
                    response = nepali_responses["comparison"]

            elif intent == "filter":
                if filtered_products:
                    names = ", ".join(
                        f"{item['name']} (NPR {item['price']})"
                        for item in filtered_products
                    )
                    response = (
                        f"तपाईंको छनोटअनुसारका उत्पादनहरू: {names}।"
                    )
                else:
                    response = (
                        "माफ गर्नुहोस्! तपाईंको छनोटअनुसार उत्पादन भेटिएन।"
                    )

            elif intent == "category":
                if category:
                    if products:
                        names = ", ".join(
                            item["name"] for item in products
                        )
                        response = (
                            f"{category} श्रेणीका उत्पादनहरू: {names}।"
                        )
                    else:
                        response = (
                            f"{category} श्रेणीमा हाल उत्पादन छैन।"
                        )
                else:
                    response = nepali_responses["category"]

            elif intent == "recommendation_explanation":
                if product:
                    response = (
                        f"{product['name']} तपाईंका प्राथमिकतासँग "
                        "मेल खाने भएकाले सिफारिस गरिएको हो।"
                    )
                else:
                    response = nepali_responses[
                        "recommendation_explanation"
                    ]

            else:
                response = nepali_responses.get(
                    intent,
                    nepali_responses["unknown"]
                )

        # AI integration using Ollama
        # Automatically match the user's language and writing style

        if intent == "unknown":
            ai_response = LLMService.generate_response(
                message,
                last_product=last_product,
                conversation_history=conversation_history,
                knowledge_context=knowledge_context,
                chatbot_name=chatbot_name,
                business_type=business_type
            )

        else:
            ai_response = LLMService.generate_response(
                message,
                last_product=last_product,
                factual_response=response,
                conversation_history=conversation_history,
                knowledge_context=knowledge_context,
                chatbot_name=chatbot_name,
                business_type=business_type
            )

        # Keep the original Python response if Ollama fails
        if ai_response:
            response = ai_response

        return {
            "message": message,
            "intent": intent,
            "response": response,
            "product": product_details,
            "last_product": last_product,
            "preferences": preferences
        }