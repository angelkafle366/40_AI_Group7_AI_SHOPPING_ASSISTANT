import ollama


class LLMService:

    @staticmethod
    def generate_response(message, language="en", last_product=None):

        if language == "ne":
            language_instruction = (
                "Reply in simple, natural Nepali."
            )
        else:
            language_instruction = (
                "Reply in simple, natural English."
            )

        context = ""

        if last_product:
            context = (
                f"The shopper was previously discussing "
                f"{last_product}. Use this context only if relevant."
            )

        system_prompt = f"""
        You are KINZO, a friendly AI shopping assistant.

        {language_instruction}

        {context}

        Rules:
        1. Be friendly, clear, and helpful.
        2. Help users with general shopping questions.
        3. Do not invent product names, prices, stock,
           discounts, or product specifications.
        4. If the user asks for actual product information,
           explain that you need to check the KINZO product catalog.
        5. Keep your answers reasonably short.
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
                    "temperature": 0.3
                }
            )

            return result["message"]["content"].strip()

        except Exception as error:
            print("Ollama error:", error)
            return None