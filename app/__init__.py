from flask import Flask
import config


def create_app():
    app = Flask(_name_)
    app.secret_key = config.SECRET_KEY

    # Register product routes
    from app.routes.productroutes import product_bp
    app.register_blueprint(product_bp)

    return app