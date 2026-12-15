
from app import create_app
from app.models.interactionmodel import InteractionModel
from app.controllers.recommendationcontroller import RecommendationController

app = create_app()

# Clear previous test interactions
InteractionModel.interactions = []

# Simulate two shoppers
shopper_a = "shopper_A"
shopper_b = "shopper_B"

# Both shoppers view Classic Sunglasses
InteractionModel.record_interaction(
    shopper_a, 2, "view"
)

InteractionModel.record_interaction(
    shopper_b, 2, "view"
)

# Shopper B also views Casual Sneakers
InteractionModel.record_interaction(
    shopper_b, 1, "view"
)

# Test recommendation methods
with app.test_request_context():

    print("\n--- US-08: Collaborative Filtering ---")
    collaborative = (
        RecommendationController.recommend_similar_shoppers(
            shopper_a
        )
    )
    print(collaborative)

    print("\n--- US-09: Content-Based Filtering ---")
    content_based = (
        RecommendationController.recommend_by_features(
            shopper_a
        )
    )
    print(content_based)

    print("\n--- US-09: Hybrid Recommendations ---")
    hybrid = (
        RecommendationController.recommend_hybrid(
            shopper_a
        )
    )
    print(hybrid)
