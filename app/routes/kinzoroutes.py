from flask import Blueprint, render_template

kinzo_bp = Blueprint("kinzo", _name_)


@kinzo_bp.route("/admin/products")
def product_dashboard():
    return render_template("kinzo/products.html")