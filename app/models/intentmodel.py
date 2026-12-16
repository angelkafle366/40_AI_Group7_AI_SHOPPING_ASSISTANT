class IntentModel:

    @staticmethod
    def detect_intent(message, last_product = None):

        text = message.lower().strip()

        # Greeting
        if text.startswith(("hi", "hello", "hey", "good morning",
                            "good afternoon", "good evening")):
            return "greeting"

        # Customer support
        elif any(word in text for word in [
            "help", "support", "problem",
            "issue", "complaint", "contact"
        ]):
            return "support"
        
        # Product comparison
        elif any(word in text for word in [
            "compare", "comparison",
            "difference", "differences",
            "versus", "vs"
        ]):
            return "comparison"

        # Product Filtering - US-20
        elif any(phrase in text for phrase in [
            "under",
            "below",
            "less than",
            "more than",
            "above",
            "over",
            "between",
            "within my budget",
            "budget",
            "price range",
            "only in-stock",
            "only in stock",
            "in-stock products",
            "in stock products",
            "filter by price",
            "filter by stock",
            "show available products",
            "cheaper than", "maximum price", "max price","within", 
            "in my budget", "show me in-stock products", 
            "show me in stock products",
            "show only available products"
        ]):
            return "filter"
        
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

        # Product Price
        elif any(phrase in text for phrase in [
            "price",
            "how much",
            "cost"
        ]):
            return "price"
        
        # General Product Information
        elif any(phrase in text for phrase in [
            "tell me about",
            "describe",
            "information about",
            "details about",
            "know about"
        ]):
            return "product_info"

        # Recommendation Explanation - US-14
        elif any(phrase in text for phrase in [
            "why did you recommend",
            "why do you recommend",
            "why was this recommended",
            "why is this recommended",
            "why this product",
            "why recommended",
            "explain your recommendation"
        ]):
            return "recommendation_explanation"
        
       # Product Recommendation - US-07, US-12, US-13
        elif any(phrase in text for phrase in [
            "recommend",
            "recommendation",
            "suggest",
            "suggestion",
            "which should i buy",
            "i want something",
            "i need something",
            "i need",
            "show me recommendations",
            "show me recommended products",
            "what do you recommend",
            "recommend some products",
            "show me popular products",
            "i am a new customer",
            "i am new here"
        ]):

         return "recommendation"
        
        # Product category
        elif any(word in text for word in [
            "fashion", "electronics", "beauty",
            "home", "sports", "category"
       ]):
            return "category"

    
        # Product search
        elif any(word in text for word in [
            "search", "find", "looking for",
            "want to buy", "show me", "do you have", "have you got", 
            "i am looking for", "i'm looking for"
        ]):
            return "search"
        # US-22: Understand follow-up messages using previous context
        elif last_product and any(phrase in text for phrase in [
            "what about it",
            "what about this",
            "how about it",
            "how about this",
            "tell me more",
            "more details",
            "can you explain more",
            "does it have",
            "do they have",
            "is it good",
            "is this good"
        ]):
            return "product_info"
        # Unknown intent
        else:
            return "unknown"
