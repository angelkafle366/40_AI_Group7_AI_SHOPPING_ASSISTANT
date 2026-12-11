from flask import Flask
import config


def create_app():

    app = Flask(__name__)

    return app