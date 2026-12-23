from flask import Flask
import config


def create_app():
    app = Flask(__name__)

<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c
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
<<<<<<< HEAD
    
=======
    app.register_blueprint(kinzo_bp)

>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
=======

>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c
    return app