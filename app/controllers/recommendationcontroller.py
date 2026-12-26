from app.models.interactionmodel import InteractionModel
from app.models.productmodel import ProductModel


class RecommendationController:

    @staticmethod
    def recommend_similar_shoppers(shopper_id):

        shopper_interactions = (
            InteractionModel.get_shopper_interactions(shopper_id)
        )

        if not shopper_interactions:
            return []

        shopper_products = {
            item["product_id"]
            for item in shopper_interactions
        }

        similar_shoppers = {}

        for interaction in InteractionModel.get_all_interactions():

            other_shopper = interaction["shopper_id"]
            product_id = interaction["product_id"]

            if other_shopper == shopper_id:
                continue

            if product_id in shopper_products:
                similar_shoppers[other_shopper] = (
                    similar_shoppers.get(other_shopper, 0) + 1
                )

        if not similar_shoppers:
            return []

        best_match = max(
            similar_shoppers,
            key=similar_shoppers.get
        )

        recommended_ids = {
            item["product_id"]
            for item in InteractionModel.get_shopper_interactions(
                best_match
            )
            if item["product_id"] not in shopper_products
        }

        recommendations = []

        for product_id in recommended_ids:

            product = ProductModel.get_product_by_id(product_id)

            if product and product["stock"] > 0:
                recommendations.append(product)

        return recommendations

    @staticmethod
    def recommend_by_features(shopper_id):

        interactions = InteractionModel.get_shopper_interactions(
            shopper_id
        )

        if not interactions:
            return []

        viewed_product_ids = {
            item["product_id"]
            for item in interactions
        }

        preferred_features = set()
        preferred_categories = set()

        for product_id in viewed_product_ids:

            product = ProductModel.get_product_by_id(product_id)

            if product:
                preferred_features.update(product["features"])
                preferred_categories.add(product["category"])

        recommendations = []

        for product in ProductModel.get_all_products():

            if product["id"] in viewed_product_ids:
                continue

            if product["stock"] <= 0:
                continue

            matching_features = (
                set(product["features"]) & preferred_features
            )

            if (
                matching_features
                or product["category"] in preferred_categories
            ):
                recommendations.append(product)

        return recommendations

    # US-09: Hybrid Recommendations
    @staticmethod
    def recommend_hybrid(shopper_id):

        collaborative = (
            RecommendationController.recommend_similar_shoppers(
                shopper_id
            )
        )

        content_based = (
            RecommendationController.recommend_by_features(
                shopper_id
            )
        )

        combined = {}

        for product in collaborative + content_based:
            combined[product["id"]] = product

        return list(combined.values())

        # US-10: Personalized Product Suggestions
    @staticmethod
    def recommend_personalized(shopper_id):

        interactions = InteractionModel.get_shopper_interactions(
            shopper_id
        )

        if not interactions:
            return []

        product_scores = {}

        # Give different importance to shopper interactions
        interaction_weights = {
            "view": 1,
            "like": 3,
            "select": 5
        }

        for interaction in interactions:

            product_id = interaction["product_id"]
            interaction_type = interaction["interaction_type"]

            weight = interaction_weights.get(
                interaction_type, 0
            )

            product_scores[product_id] = (
                product_scores.get(product_id, 0) + weight
            )

        preferred_features = set()
        preferred_categories = set()

        for product_id in product_scores:

            product = ProductModel.get_product_by_id(product_id)

            if product:
                preferred_features.update(product["features"])
                preferred_categories.add(product["category"])

        recommendations = []

        for product in ProductModel.get_all_products():

            if product["id"] in product_scores:
                continue

            if product["stock"] <= 0:
                continue

            score = 0

            matching_features = (
                set(product["features"]) & preferred_features
            )

            if product["category"] in preferred_categories:
                score += 2

            score += len(matching_features)

            if score > 0:
                product_copy = product.copy()
                product_copy["recommendation_score"] = score
                recommendations.append(product_copy)

        recommendations.sort(
            key=lambda item: item["recommendation_score"],
            reverse=True
        )

        return recommendations

    # US-14: Explain Product Recommendations
    @staticmethod
    def explain_recommendation(product_id, preferences=None):

        product = ProductModel.get_product_by_id(product_id)

        if not product:
            return "Product not found."

        reasons = []

        preferences = preferences or []

        # Match shopper preferences with product features
        matching_features = [
            feature
            for feature in product.get("features", [])
            if feature.lower() in [
                preference.lower()
                for preference in preferences
            ]
        ]

        if matching_features:
            reasons.append(
                "it matches your preferences for "
                + ", ".join(matching_features)
            )

        if not reasons:
            reasons.append(
                f"it offers useful features such as "
                f"{', '.join(product.get('features', []))}"
            )

        return (
            f"I recommended {product['name']} because "
            + " and ".join(reasons)
            + "."
        )

    # US-15: Suggest Similar Products
    @staticmethod
    def recommend_similar_products(product_id):

        selected_product = ProductModel.get_product_by_id(
            product_id
        )

        if not selected_product:
            return []

        recommendations = []

        selected_features = {
            feature.lower()
            for feature in selected_product.get("features", [])
        }

        selected_category = selected_product["category"]

        for product in ProductModel.get_all_products():

            if product["id"] == product_id:
                continue

            if product["stock"] <= 0:
                continue

            matching_features = [
                feature
                for feature in product.get("features", [])
                if feature.lower() in selected_features
            ]

            same_category = (
                product["category"] == selected_category
            )

            if same_category or matching_features:

                product_copy = product.copy()

                product_copy["similarity_reasons"] = []

                if same_category:
                    product_copy["similarity_reasons"].append(
                        "Same product category"
                    )

                if matching_features:
                    product_copy["similarity_reasons"].append(
                        "Matching features: "
                        + ", ".join(matching_features)
                    )

                recommendations.append(product_copy)

        return recommendations

    