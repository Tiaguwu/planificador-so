from flask import Flask, jsonify, request, send_from_directory

from schedsim.web import comparar, simular, texto_a_lista


def crear_app():
    app = Flask(__name__)

    @app.get("/")
    def inicio():
        return send_from_directory(app.static_folder, "index.html")

    @app.post("/api/simular")
    def api_simular():
        return _responder(simular(request.get_json(silent=True) or {}))

    @app.post("/api/comparar")
    def api_comparar():
        return _responder(comparar(request.get_json(silent=True) or {}))

    @app.post("/api/procesos")
    def api_procesos():
        return _responder(texto_a_lista(request.get_json(silent=True) or {}))

    return app


def _responder(resultado):
    estado = 400 if "error" in resultado else 200
    return jsonify(resultado), estado


if __name__ == "__main__":
    crear_app().run(debug=True)