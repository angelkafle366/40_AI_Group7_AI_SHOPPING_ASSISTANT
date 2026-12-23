import ollama


class LLMService:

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