"""Web de la traducción con tablas dadas (VM-31). Aparte de web.py para no tocarlo.

Datos (todo texto, como lo escribe la página):
- modo: paginacion, segmentacion o segmentada (sin distinguir mayúsculas).
- tamanio_pagina: en paginación y segmentada.
- paginas (paginación): marcos en orden de página, "5, 2, 7, -" (- = no presente).
- segmentos: un segmento por renglón (o separados por ;), en orden de número.
  Segmentación: "base, límite". Segmentada: "límite | marcos de sus páginas".
- direcciones: paginación, como en la traducción con TLB (3500, 0x0DAC, 0b1101);
  segmentación y segmentada, pares "(segmento, desplazamiento)".
"""

import re
from dataclasses import asdict

from vmsim.direcciones import bits_desplazamiento, leer_direcciones
from vmsim.tablas import traducir_paginacion, traducir_segmentacion, traducir_segmentada_paginada

MODOS = ("paginacion", "segmentacion", "segmentada")
_NUMERO = r"0[xX][0-9a-fA-F]+|0[bB][01]+|\d+"


def traducir_tablas(datos):
    try:
        modo = str(datos.get("modo", "")).strip().lower()
        if modo not in MODOS:
            raise ValueError("modo: tiene que ser paginacion, segmentacion o segmentada")
        if modo == "paginacion":
            return _paginacion(datos)
        if modo == "segmentacion":
            return _segmentacion(datos)
        return _segmentada(datos)
    except ValueError as error:
        return {"error": str(error)}


def _paginacion(datos):
    tamanio = _leer_tamanio(datos)
    paginas = _leer_paginas(datos.get("paginas", ""), "tabla de páginas")
    tabla = dict(enumerate(paginas))
    direcciones = [d.valor for d in _leer_lista_direcciones(datos)]
    traducciones = [(d, traducir_paginacion(d, tamanio, tabla)) for d in direcciones]
    return {"modo": "paginacion", "tamanio_pagina": tamanio, "bits_desplazamiento": bits_desplazamiento(tamanio),
            "paginas": paginas, **_resultado(traducciones)}


def _segmentacion(datos):
    segmentos = []
    for numero, renglon in enumerate(_renglones(datos.get("segmentos", ""))):
        partes = re.split(r"[,\s]+", renglon)
        if len(partes) != 2:
            raise ValueError(f"segmento {numero}: escribí base y límite (ej.: 1400, 1000)")
        base, limite = (_numero(p, f"segmento {numero}") for p in partes)
        if limite < 1:
            raise ValueError(f"segmento {numero}: el límite tiene que ser mayor que 0")
        segmentos.append({"base": base, "limite": limite})
    tabla = {n: (s["base"], s["limite"]) for n, s in enumerate(segmentos)}
    traducciones = [([s, d], traducir_segmentacion(s, d, tabla)) for s, d in _leer_pares(datos)]
    return {"modo": "segmentacion", "segmentos": segmentos, **_resultado(traducciones)}


def _segmentada(datos):
    tamanio = _leer_tamanio(datos)
    segmentos = []
    for numero, renglon in enumerate(_renglones(datos.get("segmentos", ""))):
        if renglon.count("|") != 1:
            raise ValueError(f"segmento {numero}: escribí límite | marcos (ej.: 3000 | 4, 9, 1)")
        limite_texto, paginas_texto = renglon.split("|")
        limite = _numero(limite_texto.strip(), f"segmento {numero}")
        if limite < 1:
            raise ValueError(f"segmento {numero}: el límite tiene que ser mayor que 0")
        paginas = _leer_paginas(paginas_texto, f"segmento {numero}")
        segmentos.append({"limite": limite, "paginas": paginas})
    tabla = {n: (s["limite"], dict(enumerate(s["paginas"]))) for n, s in enumerate(segmentos)}
    traducciones = [([s, d], traducir_segmentada_paginada(s, d, tamanio, tabla)) for s, d in _leer_pares(datos)]
    return {"modo": "segmentada", "tamanio_pagina": tamanio, "bits_desplazamiento": bits_desplazamiento(tamanio),
            "segmentos": segmentos, **_resultado(traducciones)}


# ---------- Resultado ----------

def _resultado(traducciones):
    filas = []
    for logica, t in traducciones:
        fila = {"logica": logica, **asdict(t)}
        fila["error"] = t.error.name if t.error else None
        fila["motivo"] = t.error.value if t.error else None
        filas.append(fila)
    validas = sum(1 for f in filas if f["error"] is None)
    return {"direcciones": filas, "validas": validas, "invalidas": len(filas) - validas}


# ---------- Lectura de datos ----------

def _leer_tamanio(datos):
    try:
        tamanio = int(datos.get("tamanio_pagina"))
    except (TypeError, ValueError):
        raise ValueError("tamaño de página: tiene que ser un número entero") from None
    bits_desplazamiento(tamanio)        # valida que sea potencia de 2
    return tamanio


def _leer_paginas(texto, nombre):
    """'5, 2, -' -> [5, 2, None]; el lugar en la lista es el número de página."""
    partes = [p for p in re.split(r"[,\s]+", str(texto).strip()) if p]
    if not partes:
        raise ValueError(f"{nombre}: escribí el marco de cada página (- si no está en memoria)")
    paginas = []
    for numero, parte in enumerate(partes):
        if parte == "-":
            paginas.append(None)
        else:
            paginas.append(_numero(parte, f"{nombre}: página {numero}"))
    return paginas


def _renglones(texto):
    renglones = [r.strip() for r in re.split(r"[\n;]", str(texto)) if r.strip()]
    if not renglones:
        raise ValueError("tabla de segmentos: escribí al menos un segmento")
    return renglones


def _leer_lista_direcciones(datos):
    texto = str(datos.get("direcciones", "")).strip()
    if not texto:
        raise ValueError("direcciones: escribí al menos una dirección")
    return leer_direcciones(texto)


def _leer_pares(datos):
    """'(2, 53), (3, 0x10)' -> [(2, 53), (3, 16)]."""
    texto = str(datos.get("direcciones", "")).strip()
    if not texto:
        raise ValueError("direcciones: escribí al menos una dirección (segmento, desplazamiento)")
    pares, resto = [], texto
    patron = re.compile(rf"\s*\(\s*({_NUMERO})\s*,\s*({_NUMERO})\s*\)\s*(,|$)")
    while resto:
        coincide = patron.match(resto)
        if not coincide:
            raise ValueError(f"dirección {len(pares) + 1}: escribila como (segmento, desplazamiento), ej.: (2, 53)")
        pares.append((int(coincide.group(1), 0), int(coincide.group(2), 0)))
        resto = resto[coincide.end():]
    return pares


def _numero(texto, nombre):
    if not re.fullmatch(_NUMERO, texto):
        raise ValueError(f"{nombre}: '{texto}' no es un número")
    return int(texto, 0)


# ---------- Ejemplos para clase ----------

EJEMPLOS_TABLAS = [
    {
        "nombre": "Paginación: el desplazamiento pasa igual",
        "datos": {"modo": "paginacion", "tamanio_pagina": 4096, "paginas": "3, 7, -, 1",
                  "direcciones": "0x0ABC, 0x1ABC, 0x2010, 0x3FFF"},
        "conclusion": ("Con páginas de 4096 bytes (0x1000), los tres dígitos hexa de abajo son el desplazamiento "
                       "y pasan iguales a la dirección física: 0x1ABC va a 0x7ABC. Solo cambia el dígito de arriba, "
                       "de número de página a número de marco: por eso se yuxtapone y no hace falta sumar. "
                       "La página 2 está marcada con -: fallo de página."),
    },
    {
        "nombre": "Segmentación: base + desplazamiento",
        "datos": {"modo": "segmentacion",
                  "segmentos": "1400, 1000\n6300, 400\n4300, 400\n3200, 1100\n4700, 1000",
                  "direcciones": "(2, 53), (3, 852), (1, 399), (1, 400), (0, 1222)"},
        "conclusion": ("Las bases no son múltiplos de nada, así que la dirección física se calcula sumando: "
                       "(2, 53) va a 4300 + 53 = 4353. Antes se compara el desplazamiento con el límite: "
                       "el segmento 1 mide 400, así que 399 es su último byte y 400 ya es error de direccionamiento, "
                       "igual que (0, 1222)."),
    },
    {
        "nombre": "Segmentación paginada: los tres errores",
        "datos": {"modo": "segmentada", "tamanio_pagina": 1024, "segmentos": "3000 | 4, 9, 1\n1024 | -",
                  "direcciones": "(0, 2100), (0, 500), (0, 3000), (1, 10), (2, 0)"},
        "conclusion": ("Primero se controla el segmento y el límite, como en segmentación; recién después el "
                       "desplazamiento se parte en página y desplazamiento, como en paginación. (0, 3000) cae en la "
                       "página 2, que existe, pero el segmento mide 3000 bytes: error de direccionamiento. (1, 10) "
                       "pasa el límite pero su página no está en memoria, y el segmento 2 no existe."),
    },
]


def ejemplos_tablas():
    return [dict(e) for e in EJEMPLOS_TABLAS]
