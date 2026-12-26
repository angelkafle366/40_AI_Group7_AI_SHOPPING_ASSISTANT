from datetime import datetime


class AnalyticsModel:

    conversations = []

    @classmethod
    def record_message(cls, shopper_id, message, intent):

        record = {
            "shopper_id": shopper_id,
            "message": message,
            "intent": intent,
            "created_at": datetime.now().isoformat()
        }

        cls.conversations.append(record)

        return record

    @classmethod
    def get_total_messages(cls):
        return len(cls.conversations)

    @classmethod
    def get_total_shoppers(cls):

        shoppers = {
            item["shopper_id"]
            for item in cls.conversations
            if item["shopper_id"]
        }

        return len(shoppers)

    @classmethod
    def get_popular_intents(cls):

        intent_counts = {}

        for item in cls.conversations:

            intent = item["intent"]

            intent_counts[intent] = (
                intent_counts.get(intent, 0) + 1
            )

        return sorted(
            [
                {
                    "intent": intent,
                    "count": count
                }
                for intent, count in intent_counts.items()
            ],
            key=lambda item: item["count"],
            reverse=True
        )

    @classmethod
    def get_daily_messages(cls):

        daily_counts = {}

        for item in cls.conversations:

            date = item["created_at"][:10]

            daily_counts[date] = (
                daily_counts.get(date, 0) + 1
            )

        return [
            {
                "date": date,
                "count": count
            }
            for date, count in sorted(daily_counts.items())
        ]

    @classmethod
    def get_dashboard_summary(cls):

        return {
            "total_messages": cls.get_total_messages(),
            "total_shoppers": cls.get_total_shoppers(),
            "popular_intents": cls.get_popular_intents(),
            "daily_messages": cls.get_daily_messages()
        }