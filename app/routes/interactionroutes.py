from flask import Blueprint, request, jsonify, session
from app.controllers.interactioncontroller import InteractionController

interaction_bp = Blueprint(
    "interactions",
    __name__,
    url_prefix="/api/interactions"
)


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

@interaction_bp.route("/recommendations/similar", methods=["GET"])
def get_similar_recommendations():

    shopper_id = session.get("shopper_id")

    if not shopper_id:
        return jsonify({
            "message": "No shopping history available yet.",
            "recommendations": []
        }), 200

    from app.controllers.recommendationcontroller import RecommendationController

    recommendations = (
        RecommendationController.recommend_similar_shoppers(shopper_id)
    )

    return jsonify({
        "message": "Similar shopper recommendations",
        "recommendations": recommendations
    }), 200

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