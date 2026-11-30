from flask import Flask, send_from_directory

from discosim.servidor import bp as disco
from memsim.servidor import bp as memoria
from schedsim.servidor import bp as planificacion


def crear_app():
    app = Flask(__name__)
    app.register_blueprint(planificacion, url_prefix="/planificacion")
    app.register_blueprint(memoria, url_prefix="/memoria")
    app.register_blueprint(disco, url_prefix="/disco")

    @app.get("/")
    def portada():
        return send_from_directory(app.static_folder, "index.html")

    return app
