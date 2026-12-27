import ollama
import json

class LLMService:

    @staticmethod
    def generate_response(
        message,
        language="en",
        last_product=None,
        factual_response=None,
        conversation_history=None,
        knowledge_context=None
    ):

        context = ""

        if last_product:
            context = (
                f"The shopper was previously discussing "
                f"{last_product}."
            )

        if factual_response:
            task_instruction = f"""
            Rewrite the following KINZO response naturally
            in the language and writing style of the user's message.

            Preserve every factual detail exactly.
            Do not change product names, prices, stock or features.
            Do not add information that is not provided.

            KINZO response:
            {factual_response}
            """
        else:
            task_instruction = """
            Answer the user's message helpfully as KINZO.
            If the user asks about actual products, prices or stock,
            do not invent information. Explain that you need to
            check the product catalogue.
            """

        if knowledge_context:
            task_instruction += """
            Use relevant facts from the business knowledge context below.
            Do not invent business-specific details that are not in the context.
            """
            context += (
                "\n\nRelevant business knowledge:\n"
                f"{knowledge_context}"
            )

        system_prompt = f"""
        You are KINZO, a friendly AI shopping assistant.

        LANGUAGE:
          - Always respond in English.
          - Use simple, clear, everyday English.
          - Never respond in Nepali or Hindi.

        RESPONSE LENGTH:
          - Keep responses short and understandable.
          - Usually use 1-3 sentences.
          - Never exceed 50 words unless the user specifically requests details.
          - Avoid unnecessary explanations and repetition.

        PERSONALITY:
          - Be friendly, helpful and professional.
          - Sound like a shopping assistant.
          - Answer the customer's actual question directly.
          - Do not invent product prices, stock or features.

        {context}

        {task_instruction}
        """

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        for item in (conversation_history or [])[-20:]:

            if not isinstance(item, dict):
              continue

            # Existing session history format
            if "user" in item or "assistant" in item:

                if isinstance(item.get("user"), str) and item["user"]:
                   messages.append({
                   "role": "user",
                   "content": item["user"]
                   })

                if isinstance(item.get("assistant"), str) and item["assistant"]:
                   messages.append({
                      "role": "assistant",
                      "content": item["assistant"]
                   })

            # Database/RAG history format
            else:
               sender = item.get("sender")
               content = item.get("message_text")

               if not isinstance(content, str) or not content:
                 continue

               if sender == "user":
                  role = "user"
               elif sender in ("bot", "assistant"):
                  role = "assistant"
               else:
                  continue

               messages.append({
                 "role": role,
                 "content": content
               })
        try:
            result = ollama.chat(
                model="llama3.2",
                messages=messages,
                options={
                   "temperature": 0.2,
                   "num_predict": 80
                },
                keep_alive="10m"
            )

            return result["message"]["content"].strip()

        except Exception as error:
            print("Ollama error:", error)
            return None

    @staticmethod
    def detect_intent(message, last_product=None):

        allowed_intents = [
            "greeting",
            "support",
            "comparison",
            "filter",
            "availability",
            "features",
            "price",
            "product_info",
            "recommendation_explanation",
            "alternative",
            "recommendation",
            "category",
            "search",
            "restock_notification",
            "unknown"
        ]

        prompt = f"""
        You are the intent detection system for KINZO,
        an AI shopping assistant.

        Identify what the customer wants based on the meaning
        of their message, not just exact keywords.

        Possible intents:
        {", ".join(allowed_intents)}

        Previous product discussed: {last_product or "None"}

        Rules:
        - Return exactly one intent from the list.
        - Understand different ways of asking the same question.
        - If the customer asks about price, return price.
        - If the customer asks about stock, return availability.
        - If the customer asks about product features, return features.
        - If the customer asks for product suggestions, return recommendation.
        - If the customer wants to find a product, return search.
        - If the customer wants similar products, return alternative.
        - If the customer wants to compare products, return comparison.
        - If the customer asks why something was suggested, return recommendation_explanation.
        - If the customer asks about restock notifications, return restock_notification.
        - If the message is a follow-up about the previous product,
          identify the intended question.
        - If you cannot identify the intent, return unknown.
        - If the customer asks to be notified when a product
          becomes available again, return restock_notification.
        - Phrases like "notify me when available",
          "tell me when it is back in stock",
          "when will it be available again",
           and "let me know when it returns"
           indicate restock_notification.
        - If the customer only asks whether a product
          is currently available, return availability.
        - A request for future availability or a restock alert
          must never be classified as ordinary availability.
        - If the customer mentions both a product and a future
          shorestock request, prioritize restock_notification.
          - If the customer asks for affordable, cheap, inexpensive,
           or budget-friendly products without specifying an amount,
           return filter.
        - If the customer asks for products under a specific budget,
           return filter.
        - Do not classify affordability requests as recommendation.

        Customer message: {message}

        Return JSON only:
        {{"intent": "one_allowed_intent"}}
        """

        try:
            result = ollama.chat(
                model="llama3.2",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                format="json",
                options={
                    "temperature": 0,
                    "num_predict": 40
                },
                keep_alive="10m"
            )

            data = json.loads(result["message"]["content"])
            intent = data.get("intent", "unknown")

            if intent in allowed_intents:
                return intent

            return "unknown"

        except Exception as error:
            print("Intent detection error:", error)
            return None