from flask import Blueprint, request, jsonify
from app.controllers.productcontroller import ProductController

product_bp = Blueprint("products", __name__, url_prefix="/api/products")


# GET: Display all products
@product_bp.route("/", methods=["GET"])
def get_products():
    products = ProductController.get_all_products()
    return jsonify(products), 200


# GET: Display one product
@product_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = ProductController.get_product(product_id)

    if product:
        return jsonify(product), 200

    return jsonify({"error": "Product not found"}), 404


# POST: Add a new product
@product_bp.route("/", methods=["POST"])
def add_product():
    data = request.get_json(silent=True) or {}

    product = ProductController.add_product(data)

    if product:
        return jsonify({
            "message": "Product added successfully",
            "product": product
        }), 201

    return jsonify({"error": "Invalid product information"}), 400


# PUT: Update an existing product
@product_bp.route("/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    data = request.get_json(silent=True) or {}

    product = ProductController.update_product(product_id, data)

    if product:
        return jsonify({
            "message": "Product updated successfully",
            "product": product
        }), 200

    return jsonify({"error": "Product not found or invalid information"}), 400


# DELETE: Remove a product
@product_bp.route("/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    deleted = ProductController.delete_product(product_id)

    if deleted:
        return jsonify({"message": "Product deleted successfully"}), 200

    return jsonify({"error": "Product not found"}), 404
# US-04: GET PRODUCT FEATURES
@product_bp.route("/<int:product_id>/features", methods=["GET"])
def get_product_features(product_id):
    features = ProductController.get_product_features(product_id)

    if features:
        return jsonify(features), 200

    return jsonify({"error": "Product not found"}), 404
# US-16: CHECK PRODUCT AVAILABILITY
@product_bp.route("/<int:product_id>/availability", methods=["GET"])
def get_product_availability(product_id):

    availability = ProductController.get_product_availability(product_id)

    if availability:
        return jsonify(availability), 200

    return jsonify({"error": "Product not found"}), 404