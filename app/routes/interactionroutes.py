from flask import Blueprint, request, jsonify, session
from app.controllers.interactioncontroller import InteractionController
from app.controllers.recommendationcontroller import RecommendationController
from app.models.productmodel import ProductModel

interaction_bp = Blueprint(
    "interactions",
    __name__,
    url_prefix="/api/interactions"
)


# Record shopper interaction
@interaction_bp.route("/", methods=["POST"])
def record_interaction():

    data = request.get_json()

    if not data:
        return jsonify({"error": "Interaction data is required"}), 400

    product_id = data.get("product_id")
    interaction_type = data.get("interaction_type")

    if not isinstance(product_id, int) or isinstance(product_id, bool):
        return jsonify({"error": "Valid product ID is required"}), 400

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        shopper_id = session["shopper_id"] = str(
            __import__("uuid").uuid4()
        )

    result = InteractionController.record_interaction(
        shopper_id,
        product_id,
        interaction_type
    )

    if result is None:
        return jsonify({"error": "Invalid interaction"}), 400

    return jsonify({
        "message": "Interaction recorded successfully"
    }), 201


# US-08: Collaborative filtering
@interaction_bp.route("/recommendations/similar", methods=["GET"])
def get_similar_recommendations():

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        return jsonify({
            "message": "No shopping history available yet.",
            "recommendations": []
        }), 200

    recommendations = (
        RecommendationController.recommend_similar_shoppers(
            shopper_id
        )
    )

    return jsonify({
        "message": "Similar shopper recommendations",
        "recommendations": recommendations
    }), 200


# US-09: Content-based filtering
@interaction_bp.route("/recommendations/features", methods=["GET"])
def get_feature_recommendations():

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        return jsonify({
            "message": "No shopping history available yet.",
            "recommendations": []
        }), 200

    recommendations = (
        RecommendationController.recommend_by_features(
            shopper_id
        )
    )

    return jsonify({
        "message": "Feature-based recommendations",
        "recommendations": recommendations
    }), 200


# US-09: Hybrid recommendations
@interaction_bp.route("/recommendations/hybrid", methods=["GET"])
def get_hybrid_recommendations():

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        return jsonify({
            "message": "No shopping history available yet.",
            "recommendations": []
        }), 200

    recommendations = (
        RecommendationController.recommend_hybrid(
            shopper_id
        )
    )

    return jsonify({
        "message": "Hybrid recommendations",
        "recommendations": recommendations
    }), 200


# Get shopper interaction history
@interaction_bp.route("/history", methods=["GET"])
def get_interaction_history():

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        return jsonify({
            "interactions": []
        }), 200

    interactions = InteractionController.get_shopper_interactions(
        shopper_id
    )

    return jsonify({
        "interactions": interactions
    }), 200

# US-10: Personalized recommendations
@interaction_bp.route("/recommendations/personalized", methods=["GET"])
def get_personalized_recommendations():

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        return jsonify({
            "message": "No shopping history available yet.",
            "recommendations": []
        }), 200

    recommendations = (
        RecommendationController.recommend_personalized(
            shopper_id
        )
    )

    return jsonify({
        "message": "Personalized recommendations",
        "recommendations": recommendations
    }), 200

# US-14: Explain why a product was recommended
@interaction_bp.route(
    "/recommendations/explain/<int:product_id>",
    methods=["GET"]
)
def explain_recommendation(product_id):

    preferences = session.get("preferences", [])

    explanation = (
        RecommendationController.explain_recommendation(
            product_id,
            preferences
        )
    )

    if explanation == "Product not found.":
        return jsonify({"error": explanation}), 404

    return jsonify({
        "product_id": product_id,
        "explanation": explanation
    }), 200

# US-15: Suggest similar products
@interaction_bp.route(
    "/recommendations/similar-products/<int:product_id>",
    methods=["GET"]
)
def get_similar_products(product_id):

    recommendations = (
        RecommendationController.recommend_similar_products(
            product_id
        )
    )

    if ProductModel.get_product_by_id(product_id) is None:
        return jsonify({
            "error": "Product not found"
        }), 404

    return jsonify({
        "message": "Similar products found",
        "recommendations": recommendations
    }), 200