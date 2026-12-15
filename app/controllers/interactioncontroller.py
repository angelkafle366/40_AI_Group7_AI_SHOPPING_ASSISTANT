from app.models.interactionmodel import InteractionModel


class InteractionController:

    @staticmethod
    def record_interaction(shopper_id, product_id, interaction_type):

        if not shopper_id:
            return None

        if not isinstance(product_id, int):
            return None

        if interaction_type not in ["view", "like", "select"]:
            return None

        return InteractionModel.record_interaction(
            shopper_id,
            product_id,
            interaction_type
        )

    @staticmethod
    def get_shopper_interactions(shopper_id):

        return InteractionModel.get_shopper_interactions(shopper_id)
