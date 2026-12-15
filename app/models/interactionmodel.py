class InteractionModel:

    # Temporary shopper interaction records
    interactions = []

    @classmethod
    def record_interaction(cls, shopper_id, product_id, interaction_type):

        interaction = {
            "shopper_id": shopper_id,
            "product_id": product_id,
            "interaction_type": interaction_type
        }

        cls.interactions.append(interaction)

        return interaction

    @classmethod
    def get_shopper_interactions(cls, shopper_id):

        return [
            interaction
            for interaction in cls.interactions
            if interaction["shopper_id"] == shopper_id
        ]

    @classmethod
    def get_all_interactions(cls):

        return cls.interactions

    @classmethod
    def get_interaction_count(cls):
        return len(cls.interactions)

    