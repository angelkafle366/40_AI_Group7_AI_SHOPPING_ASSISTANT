import ollama


class LLMService:

    @staticmethod
    def detect_intent(message, last_product=None):

        allowed_intents = [
            "greeting",
            "support",
            "recommendation_explanation",
            "price",
            "recommendation",
            "search",
            "comparison",
            "filter",
            "alternative",
            "restock_notification",
            "availability",
            "product_info",
            "features",
            "category",
            "unknown"
        ]

        system_prompt = f"""
You are the intent detection system for KINZO,
an AI shopping assistant.

Identify what the customer wants from their message.

Possible intents:
{", ".join(allowed_intents)}

Previous product in conversation: {last_product}

Rules:
- Understand natural language, not just keywords.
- Understand English, Nepali and Roman Nepali.
- Consider the previous conversation when identifying follow-ups.
- Return exactly ONE intent from the allowed list.
- Do not explain your answer.
- Do not return anything except the intent name.
"""

        try:
            result = ollama.chat(
                model="llama3.2",
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                options={
                    "temperature": 0
                },
                keep_alive="10m"
            )

            detected_intent = (
                result["message"]["content"]
                .strip()
                .lower()
                .split()[0]
                .strip(".,:;\"'")
            )

            if detected_intent in allowed_intents:
                return detected_intent

            return None

        except Exception as error:
            print("Intent detection error:", error)
            return None

    @staticmethod
    def generate_response(
        message,
        language=None,
        last_product=None,
        factual_response=None
    ):

        context = ""

        if last_product:
            context = (
                f"The shopper was previously discussing "
                f"{last_product}. Use this context only when relevant."
            )

        if factual_response:
            task_instruction = f"""
            Rewrite the following KINZO response naturally.

            IMPORTANT:
            - Match the language used in the user's message.
            - Match the user's writing script.
            - Romanized Nepali must stay Romanized Nepali.
            - Devanagari Nepali must stay in Devanagari.
            - English must stay in English.
            - Do not unnecessarily use Hindi.
            - Use simple, everyday conversational words.
            - Do not change any factual information.
            - Do not change product names, prices, stock or features.
            - Do not add new information.

            Original KINZO response:
            {factual_response}
            """

        else:
            task_instruction = """
            Answer the user's message as a friendly shopping assistant.

            Match the language and writing style of the user's message.

            If the user uses Romanized Nepali, reply in Romanized Nepali.
            Do not convert it into Devanagari Nepali.

            If the user uses Devanagari Nepali, reply in Devanagari.

            If the user uses English, reply in English.

            Never unnecessarily switch to Hindi.

            Do not invent product names, prices, stock,
            discounts or specifications.

            For actual product information, rely on the
            KINZO product catalogue rather than guessing.
            """

        system_prompt = f"""
        You are KINZO, a friendly AI shopping assistant.

        LANGUAGE AND WRITING STYLE:

        1. Automatically identify the language of the latest message.
        2. Reply in the same language.
        3. Match the script used by the user.
        4. For Romanized Nepali, use Romanized Nepali.
        5. For Devanagari Nepali, use Devanagari Nepali.
        6. For English, use English.
        7. For mixed language, respond naturally using a similar mix.
        8. Support other languages when possible.
        9. Do not automatically turn Nepali into Hindi.

        CONVERSATION STYLE:

        1. Use simple everyday words.
        2. Be friendly and natural.
        3. Avoid overly formal or textbook language.
        4. Keep answers reasonably short.
        5. Do not sound robotic.

        {context}

        {task_instruction}
        """

        try:
            result = ollama.chat(
                model="llama3.2",
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                options={
                    "temperature": 0.2
                },
                keep_alive="10m"
            )

            return result["message"]["content"].strip()

        except Exception as error:
            print("Ollama error:", error)
            return None