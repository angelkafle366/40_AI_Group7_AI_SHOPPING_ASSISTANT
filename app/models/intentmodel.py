class IntentModel:

    @staticmethod
    def detect_intent(message):

        text = message.lower().strip()

        # Greeting
        if text.startswith(("hi", "hello", "hey", "good morning",
                            "good afternoon", "good evening")):
            return "greeting"