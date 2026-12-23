from flask import Flask

from app.routes.kinzoroutes import kinzo_bp


def create_app():
    app = Flask(__name__)

<<<<<<< HEAD
    app.secret_key = config.SECRET_KEY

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
    
=======
    app.register_blueprint(kinzo_bp)

>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
    return app