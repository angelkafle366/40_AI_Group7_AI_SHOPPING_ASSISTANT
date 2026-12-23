from flask import Blueprint, render_template

kinzo_bp = Blueprint("kinzo", __name__)

# KINZO HOME PAGE.........
@kinzo_bp.route("/")
def home():
    return render_template("home.html")

@kinzo_bp.route("/")
def home():
    return render_template("home.html")


@kinzo_bp.route("/features")
def features():
    return render_template("features.html")


@kinzo_bp.route("/pricing")
def pricing():
    return render_template("pricing.html")


@kinzo_bp.route("/chatbot")
def chatbot_page():
    return render_template("kinzo/chatbot.html")


@kinzo_bp.route("/admin/dashboard")
def admin_dashboard():
    return render_template("admin_dashboard.html")


@kinzo_bp.route("/admin/products")
def product_dashboard():
    return render_template("products.html")


@kinzo_bp.route("/chatbot")
def chatbot_page():
    return render_template("kinzo/chatbot.html")

# KINZO PRICING PAGE
@kinzo_bp.route("/pricing")
def pricing():
    return render_template("pricing.html")

# KINZO FEATURES PAGE
@kinzo_bp.route("/features")
def features():
    return render_template("features.html")