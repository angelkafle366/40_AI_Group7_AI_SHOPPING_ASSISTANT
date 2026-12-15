from app import create_app
from app.models.interactionmodel import InteractionModel
from app.controllers.recommendationcontroller import RecommendationController

app = create_app()

InteractionModel.interactions = []

shopper_id = "shopper_test"

# Record shopper behaviour
InteractionModel.record_interaction(shopper_id, 2, "view")
InteractionModel.record_interaction(shopper_id, 2, "like")
InteractionModel.record_interaction(shopper_id, 2, "select")

with app.test_request_context():

    print("\n--- US-10: Personalized Recommendations ---")

    recommendations = (
        RecommendationController.recommend_personalized(shopper_id)
    )

    print(recommendations)
