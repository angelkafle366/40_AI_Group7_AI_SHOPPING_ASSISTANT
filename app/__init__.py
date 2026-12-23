from flask import Flask

from app.routes.kinzoroutes import kinzo_bp


def create_app():

    app = Flask(__name__)

    app.register_blueprint(kinzo_bp)

    return app