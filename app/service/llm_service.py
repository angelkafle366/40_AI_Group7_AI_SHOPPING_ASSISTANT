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