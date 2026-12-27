
from flask import Flask, g, jsonify
import config

from app.extensions import limiter


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024 + 65536
    app.secret_key = config.SECRET_KEY
    limiter.init_app(app)

    @app.errorhandler(429)
    def handle_rate_limit_error(error):
        return jsonify({
            "success": False,
            "message": "Too many requests. Please try again later.",
            "error": "rate_limit_exceeded"
        }), 429

    @app.after_request
    def set_frame_policy(response):
        if getattr(g, "allow_public_widget_iframe", False):
            response.headers.pop("X-Frame-Options", None)
            response.headers["Content-Security-Policy"] = "frame-ancestors *"
        else:
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["Content-Security-Policy"] = (
                "frame-ancestors 'none'"
            )
        return response

    
    from app.routes.chatbotcustomizationroutes import chatbot_customization_bp
    app.register_blueprint(chatbot_customization_bp)

    
    from app.routes.kinzoroutes import kinzo_bp
    app.register_blueprint(kinzo_bp)

    from app.routes.productroutes import product_bp
    app.register_blueprint(product_bp)

    from app.routes.categoryroutes import category_bp
    app.register_blueprint(category_bp)

    from app.routes.chatbotroutes import chatbot_bp
    app.register_blueprint(chatbot_bp)

    from app.routes.interactionroutes import interaction_bp
    app.register_blueprint(interaction_bp)

    from app.routes.userroutes import user_bp
    app.register_blueprint(user_bp)

    from app.routes.dashboardroutes import dashboard_api_bp
    app.register_blueprint(dashboard_api_bp)

    from app.routes.chatbotmanagementroutes import chatbot_management_bp
    app.register_blueprint(chatbot_management_bp)

    from app.routes.knowledgebaseroutes import knowledge_bp
    app.register_blueprint(knowledge_bp)

    from app.routes.chatbotpublishingroutes import chatbot_publishing_bp
    app.register_blueprint(chatbot_publishing_bp)

    from app.routes.publicchatroutes import public_chat_bp
    app.register_blueprint(public_chat_bp)

    from app.routes.analyticsroutes import analytics_bp
    app.register_blueprint(analytics_bp)
    
    return app
