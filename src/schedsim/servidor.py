from flask import Blueprint, jsonify, request, send_from_directory

from schedsim.web import comparar, simular, texto_a_lista

bp = Blueprint("planificacion", __name__, static_folder="static")


@bp.get("/")
def inicio():
    return send_from_directory(bp.static_folder, "index.html")


@bp.post("/api/simular")
def api_simular():
    return _responder(simular(request.get_json(silent=True) or {}))


@bp.post("/api/comparar")
def api_comparar():
    return _responder(comparar(request.get_json(silent=True) or {}))


@bp.post("/api/procesos")
def api_procesos():
    return _responder(texto_a_lista(request.get_json(silent=True) or {}))


def _responder(resultado):
    estado = 400 if "error" in resultado else 200
    return jsonify(resultado), estado
