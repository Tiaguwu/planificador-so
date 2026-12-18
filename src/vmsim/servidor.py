from flask import Blueprint, jsonify, request, send_from_directory

from vmsim.web import comparar, ejemplos, ejemplos_traduccion, simular, traducir_accesos
from vmsim.foto import victima_desde_texto
from vmsim.web_tablas import calcular_tasa_tlb, ejemplos_tablas, traducir_tablas

bp = Blueprint("memoria_virtual", __name__, static_folder="static")


@bp.get("/")
def inicio():
    return send_from_directory(bp.static_folder, "index.html")


@bp.post("/api/simular")
def api_simular():
    return _responder(simular(request.get_json(silent=True) or {}))


@bp.post("/api/comparar")
def api_comparar():
    return _responder(comparar(request.get_json(silent=True) or {}))


@bp.get("/api/ejemplos")
def api_ejemplos():
    return jsonify(ejemplos())


@bp.post("/api/traducir")
def api_traducir():
    return _responder(traducir_accesos(request.get_json(silent=True) or {}))


@bp.get("/api/ejemplos-traduccion")
def api_ejemplos_traduccion():
    return jsonify(ejemplos_traduccion())


@bp.post("/api/tablas")
def api_tablas():
    return _responder(traducir_tablas(request.get_json(silent=True) or {}))


@bp.get("/api/ejemplos-tablas")
def api_ejemplos_tablas():
    return jsonify(ejemplos_tablas())


@bp.post("/api/tasa-tlb")
def api_tasa_tlb():
    return _responder(calcular_tasa_tlb(request.get_json(silent=True) or {}))


@bp.post("/api/victima")
def api_victima():
    return _responder(victima_desde_texto(request.get_json(silent=True) or {}))


def _responder(resultado):
    estado = 400 if "error" in resultado else 200
    return jsonify(resultado), estado
