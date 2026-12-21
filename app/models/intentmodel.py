class IntentModel:

    @staticmethod
    def detect_intent(message, last_product = None):

        text = message.lower().strip()
        # US-25: Basic Nepali Intent Detection

        # Nepali greeting
        if any(word in text for word in ["नमस्ते", "नमस्कार"]):
            return "greeting"

        # Nepali customer support
        elif any(word in text for word in [
            "मद्दत", "सहयोग", "समस्या", "गुनासो"
        ]):
            return "support"

        # Nepali price questions
        elif any(word in text for word in [
            "मूल्य", "कति पर्छ", "कति हो", "कति रुपैयाँ"
        ]):
            return "price"

        # US-18: Restock notification requests
        if any(phrase in text for phrase in [
        "notify me",
        "alert me",
        "let me know when",
        "tell me when",
        "inform me when",
        "back in stock",
        "restock notification",
        "notify me when available",
        ]):
            return "restock_notification"

        # Nepali availability questions
        elif any(word in text for word in [
            "उपलब्ध", "स्टक", "पाइन्छ"
        ]):
            return "availability"

        # Nepali product comparison
        elif any(word in text for word in [
            "तुलना", "फरक", "कुन राम्रो"
        ]):
            return "comparison"

        # Nepali product filtering
        elif any(word in text for word in [
            "भन्दा कम", "भन्दा बढी", "बजेट", "मूल्य सीमा"
        ]):
            return "filter"

        # Nepali product features
        elif any(word in text for word in [
            "विशेषता", "विशेषताहरू", "फिचर"
        ]):
            return "features"

        # Nepali product information
        elif any(word in text for word in [
            "जानकारी", "विवरण", "बारेमा"
        ]):
            return "product_info"

        # Nepali recommendation explanation
        elif any(word in text for word in [
            "किन सिफारिस", "किन सुझाव", "किन छान्नुभयो"
        ]):
            return "recommendation_explanation"

        # Nepali recommendations
        elif any(word in text for word in [
            "सिफारिस", "सुझाव", "सुझाउनु"
        ]):
            return "recommendation"

        # Nepali alternatives
        elif any(word in text for word in [
            "विकल्प", "अर्को उत्पादन", "अरू उत्पादन"
        ]):
            return "alternative"

        # Nepali category
        elif any(word in text for word in [
            "श्रेणी", "क्याटेगोरी"
        ]):
            return "category"

        # Nepali product search
        elif any(word in text for word in [
            "खोज्नु", "खोजिदिनु", "चाहियो",
            "मलाई चाहिन्छ", "किन्न चाहन्छु",
            "देखाउनुहोस्", "खोज्दै छु"
        ]):
            return "search"

        # Greeting
        if text in [
            "hi", "hello", "hey",
            "good morning", "good afternoon", "good evening"
        ] or text.startswith((
            "hi ", "hello ", "hey ",
            "good morning ", "good afternoon ", "good evening "
        )):
            return "greeting"

        # US-22: Nepali follow-up messages
        elif last_product and any(phrase in text for phrase in [
            "यसको मूल्य",
            "यसको मूल्य कति",
            "यसको स्टक",
            "यो उपलब्ध छ",
            "यसको विशेषता",
            "यसको जानकारी",
            "यसको बारेमा",
        ]):
            if any(word in text for word in ["मूल्य", "कति"]):
                return "price"
            elif any(word in text for word in ["स्टक", "उपलब्ध"]):
                return "availability"
            elif "विशेषता" in text:
                return "features"
            else:
                return "product_info"
            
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
            "is this good",
            "does this come in other colours",
            "tell me about that",
        ]):
            return "product_info"
        
        # Customer support
        elif any(word in text for word in [
                "customer support",
                "technical support",
                "contact support",
                "contact customer service",
                "i need help with a problem",
                "i have a problem",
                "i have an issue",
                "something went wrong",
                "report a problem",
                "make a complaint",
                "i want to complain",
                "customer service",
                "speak to someone",
                "talk to an agent",
                "human support"
        ]):
            return "support"
        
        # Product comparison
        elif any(phrase in text for phrase in [
            "compare",
            "comparison",
            "difference",
            "differences",
            "versus",
            "vs",
            "which is better",
            "which one is better",
            "better between",
            "compare these",
            "which should i choose",
            "which one should i buy",
            "what is the difference between",
            "compare both",
            "help me choose between",
            "which is more suitable",
            "which one is best"
        ]):
            return "comparison"

        # Product Filtering - US-20
        elif any(phrase in text for phrase in [
            "under",
            "below",
            "less than",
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
            "show me available products", 
            "cheaper than", "maximum price", "max price",
            "in my budget", "show me in-stock products", 
            "show me in stock products",
            "show only available products"
        ]):
            return "filter"
        
        # Product availability
        elif any(phrase in text for phrase in [
            "available",
            "availability",
            "in stock",
            "stock",
            "is it available",
            "do you have this",
            "can i buy this",
            "is this in stock",
            "is this product available",
            "is it out of stock",
            "do you have it in stock",
            "can i purchase this",
            "can i get this",
            "is this still available",
            "has this product sold out",
            "is this sold out",
            "is this out of stock"
        ]):
            return "availability"

        # Product features
        elif any(phrase in text for phrase in [
            "feature",
            "features",
            "specification",
            "specifications",
            "what can it do",
            "what is it made of",
            "what are its benefits",
            "what does it include",
            "what functions does it have"
        ]):
            return "features"

        # Product Price
        elif any(phrase in text for phrase in [
            "price",
            "how much",
            "cost",
            "what does it cost",
            "how expensive",
            "how much is it",
            "how much does it cost",
            "what is the cost",
            "what's the price",
            "what is its price",
            "tell me the price",
            "how much does this sell for",
            "what is the selling price",
            "price of this product",
            "how much do i need to pay"
        ]):
            return "price"
        
        # General Product Information
        elif any(phrase in text for phrase in [
            "tell me about",
            "describe",
            "information about",
            "details about",
            "know about",
            "more information",
            "give me details",
            "product details",
            "tell me more about",
            "i want to know about",
            "can you explain",
            "explain this product",
            "what is this product",
            "what is this"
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
            "explain your recommendation",
            "why did you suggest",
            "why are you suggesting",
            "what made you recommend",
            "why did you choose this",
            "why this recommendation"
        ]):
            return "recommendation_explanation"

        # US-19: Alternative Product Requests
        elif any(phrase in text for phrase in [
            "show me another one",
            "show me alternatives",
            "find an alternative",
            "suggest an alternative",
            "other available products",
            "something similar",
            "another similar product",
            "what else is available",
            "show me other options",
            "alternative products"
        ]):
            return "alternative"
        
        # Product Recommendation - US-07, US-12, US-13
        elif any(phrase in text for phrase in [
            "recommend",
            "recommendation",
            "suggest",
            "suggestion",
            "i want something",
            "i need something",
            "show me recommendations",
            "show me recommended products",
            "what do you recommend",
            "recommend some products",
            "show me popular products",
            "i am a new customer",
            "i am new here",
            "i am looking for something",
            "i'm looking for something",
            "i need something for",
            "i want something for",
            "something suitable for",
            "something comfortable",
            "something affordable",
            "something lightweight",
            "help me decide",
            "what would you suggest"
        ]):

         return "recommendation"
        
        # Product category
        elif any(word in text for word in [
            "fashion", "electronics", "beauty",
            "home", "sports", "category"
       ]):
            return "category"


        # Product Search - US-24
        elif any(phrase in text for phrase in [
            "search",
            "find",
            "looking for",
            "want to buy",
            "show me",
            "do you have",
            "have you got",
            "i am looking for",
            "i'm looking for",
            "i need a",
            "i need an",
            "i need",
            "i want a",
            "i want an",
            "i want",
            "looking to purchase",
            "help me find",
            "can you find",
            "i am searching for",
            "i'm searching for",
            "i would like to buy",
            "i would like",
            "get me",
            "i am interested in",
            "i'm interested in",
            "i am after",
            "i'm after",
            "can you help me find",
            "show me some",
            "do you sell"
        ]):
            return "search"

        # Unknown intent
        else:
            return "unknown"


        