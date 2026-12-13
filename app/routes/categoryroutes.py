from flask import Blueprint, request, jsonify
from app.controllers.categorycontroller import CategoryController


category_bp = Blueprint(
    "categories",
    __name__,
    url_prefix="/api/categories"
)
