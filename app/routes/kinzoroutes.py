from flask import Blueprint, abort, g, make_response, render_template

from app.auth import login_required
from app.models.publicchatmodel import PublicChatModel
from app.service.chatbotdesigns import get_public_chatbot_design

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
@login_required(role="admin")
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
@login_required(role="client")
def dashboard():
    return render_template("dashboard.html")

@kinzo_bp.route("/chatbots")
@login_required(role="client")
def chatbot_management_page():
    return render_template("kinzo/chatbots.html")

@kinzo_bp.route("/knowledge")
@login_required(role="client")
def knowledge_page():
    return render_template("kinzo/knowledge.html")


@kinzo_bp.route("/customization")
@login_required(role="client")
def customization_page():
    return render_template("customization.html")

@kinzo_bp.route("/publishing")
@login_required(role="client")
def publishing_page():
    return render_template("publishing.html")


@kinzo_bp.route("/analytics")
@login_required(role="client")
def analytics_page():
    return render_template("analytics.html")


@kinzo_bp.route("/widget/<token>")
def public_chat_widget(token):
    chatbot = PublicChatModel.get_published_chatbot(token)
    if not chatbot:
        abort(404)

    design = get_public_chatbot_design(chatbot)

    response = make_response(render_template(
        "kinzo/public_widget.html",
        token=token,
        chatbot=chatbot,
        design=design
    ))
    g.allow_public_widget_iframe = True
    return response