import ollama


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

        LANGUAGE RULES:

        1. Automatically identify the language of the user's message.
        2. Reply in the same language.
        3. Match the user's writing style and script.
        4. Romanized Nepali input must receive Romanized Nepali.
        5. Devanagari Nepali input must receive Devanagari Nepali.
        6. English input must receive English.
        7. For other languages, reply in that language too.
        8. For mixed-language messages, respond naturally
           using a similar language mix.
        9. Never unnecessarily switch to Hindi.

        FRIENDLY LANGUAGE RULES:

        1. Use simple everyday words.
        2. Sound friendly and conversational.
        3. Avoid complicated or overly formal words.
        4. Keep responses short and clear.
        5. Do not sound like a textbook or robot.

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

        messages.append({
            "role": "user",
            "content": message
        })

        try:
            result = ollama.chat(
                model="llama3.2",
                messages=messages,
                options={
                    "temperature": 0.2
                }
            )

            return result["message"]["content"].strip()

        except Exception as error:
            print("Ollama error:", error)
            return None