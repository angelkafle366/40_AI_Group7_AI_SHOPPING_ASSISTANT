from flask import Blueprint, render_template
from flask import Blueprint, render_template, session, redirect, url_for
kinzo_bp = Blueprint("kinzo", __name__)

# KINZO HOME PAGE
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

@kinzo_bp.route("/register")
def register_page():
    return render_template("register.html")


@kinzo_bp.route("/login")
def login_page():
    return render_template("login.html")


@kinzo_bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("kinzo.login_page"))

    return render_template("dashboard.html")

@kinzo_bp.route("/chatbots")
def chatbot_management_page():

    if "user_id" not in session:
        return redirect(url_for("kinzo.login_page"))

    return render_template("kinzo/chatbots.html")

@kinzo_bp.route("/knowledge")
def knowledge_page():

    if "user_id" not in session:
        return redirect(url_for("kinzo.login_page"))

    return render_template("kinzo/knowledge.html")


@kinzo_bp.route("/customization")
def customization_page():
    if "user_id" not in session:
        return redirect(url_for("kinzo.login_page"))

    return render_template("customization.html")


@kinzo_bp.route("/publishing")
def publishing_page():
    if "user_id" not in session:
        return redirect(url_for("kinzo.login_page"))

    return render_template("publishing.html")


@kinzo_bp.route("/analytics")
def analytics_page():
    if "user_id" not in session:
        return redirect(url_for("kinzo.login_page"))

    return render_template("analytics.html")