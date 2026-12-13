class IntentModel:

    @staticmethod
    def detect_intent(message):

        text = message.lower().strip()

        # Greeting
        if text.startswith(("hi", "hello", "hey", "good morning",
                            "good afternoon", "good evening")):
            return "greeting"

        # Product availability
        elif any(word in text for word in [
            "available", "availability", "in stock", "stock"
        ]):
            return "availability"

        # Product features
        elif any(word in text for word in [
            "feature", "features", "what does",
            "specification", "specifications"
        ]):
            return "features"

        # Product category
        elif any(word in text for word in [
            "fashion", "electronics", "beauty",
            "home", "sports", "category"
        ]):
            return "category"

        # Unknown intent
        else:
            return "unknown"
