from flask import Blueprint, request, jsonify
from app.controllers.categorycontroller import CategoryController


category_bp = Blueprint(
    "categories",
    __name__,
    url_prefix="/api/categories"
)

# US-05: GET PRODUCTS BY CATEGORY
@category_bp.route("/<string:category_name>/products", methods=["GET"])
def get_products_by_category(category_name):

    products = CategoryController.get_products_by_category(
        category_name
    )

    if products is None:
        return jsonify({"error": "Invalid category"}), 400

    return jsonify({
        "category": category_name,
        "products": products
    }), 200