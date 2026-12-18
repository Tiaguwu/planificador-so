"""Web de la traducción con tablas dadas (VM-31). Aparte de web.py para no tocarlo.

Datos (todo texto, como lo escribe la página):
- modo: paginacion, segmentacion o segmentada (sin distinguir mayúsculas).
- tamanio_pagina y bits_direccion (16 si falta): en paginación (VM-36); memoria_fisica,
  opcional, como número o potencia de 2 ("2^32") (VM-39).
- paginas (paginación): marcos en orden de página, "5, 2, 7, -" (- = no presente).
- segmentos (segmentación): un renglón por segmento (o separados por ;), en orden de
  número, con "base, límite".
- segmentada (VM-33, como en la práctica): bits_segmento, bits_pagina, bits_offset;
  base_segmentos (1000), entrada_segmento y entrada_pagina (1) en la unidad de la memoria;
  segmentos: un renglón por segmento cargado, "segmento | dónde empieza su tabla de
  páginas | página:marco, ..." (marco - = página no cargada).
- direcciones: paginación, como en la traducción con TLB (3500, 0x0DAC, 0b1101);
  segmentación, pares "(segmento, desplazamiento)"; segmentada, números sueltos, y una
  tira de 0 y 1 con tantas cifras como bits tiene el formato se lee en binario.
"""

import re
from dataclasses import asdict

from vmsim.calculos import calcular_paginacion, tasa_aciertos_necesaria
from vmsim.direcciones import bits_desplazamiento, leer_direcciones
from vmsim.segpag import Formato, Segmento, Tablas, traducir_segpag
from vmsim.tablas import traducir_paginacion, traducir_segmentacion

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
    calculos = calcular_paginacion(_entero(datos, "bits_direccion", "bits de la dirección lógica", 16), tamanio,
                                   _potencia_o_entero(datos.get("memoria_fisica"), "memoria física"))
    paginas = _leer_paginas(datos.get("paginas", ""), "tabla de páginas")
    if len(paginas) > calculos.max_paginas:
        raise ValueError(f"tabla de páginas: con {calculos.bits_pagina} bits de página hay como máximo "
                         f"{calculos.max_paginas} páginas, y la tabla tiene {len(paginas)}")
    if calculos.marcos is not None:
        for pagina, marco in enumerate(paginas):
            if marco is not None and marco >= calculos.marcos:
                raise ValueError(f"tabla de páginas: la página {pagina} dice marco {marco}, pero con esa memoria "
                                 f"física hay {calculos.marcos} marcos (0 a {calculos.marcos - 1})")
    tabla = dict(enumerate(paginas))
    direcciones = _leer_numeros_por_bits(datos, calculos.bits_direccion)
    for numero, direccion in enumerate(direcciones, start=1):
        if direccion >= 2 ** calculos.bits_direccion:
            raise ValueError(f"dirección {numero}: {direccion} no entra en {calculos.bits_direccion} bits")
    traducciones = [(d, traducir_paginacion(d, tamanio, tabla)) for d in direcciones]
    return {"modo": "paginacion", "tamanio_pagina": tamanio, "bits_desplazamiento": bits_desplazamiento(tamanio),
            "paginas": paginas, "calculos": asdict(calculos), **_resultado(traducciones)}


def _segmentacion(datos):
    formato = _formato_segmentacion(datos)
    segmentos, vistos = [], set()
    for indice, renglon in enumerate(_renglones(datos.get("segmentos", ""))):
        explicito = re.fullmatch(r"\s*(\S+?)\s*:\s*(.*)", renglon)
        segmento = _numero(explicito.group(1), f"tabla de segmentos, renglón {indice + 1}") if explicito else indice
        donde = f"tabla de segmentos, renglón {indice + 1} (segmento {segmento})"
        partes = [p for p in re.split(r"[,\s]+", explicito.group(2) if explicito else renglon) if p]
        if formato and segmento >= 2 ** formato["bits_segmento"]:
            raise ValueError(f"{donde}: con {formato['bits_segmento']} bits los segmentos van de 0 a {2 ** formato['bits_segmento'] - 1}")
        if segmento in vistos:
            raise ValueError(f"{donde}: el segmento {segmento} ya está en otro renglón")
        vistos.add(segmento)
        if len(partes) == 1 and formato:
            partes.append(str(2 ** formato["bits_offset"]))       # sin límite: el tamaño máximo de un segmento
        if len(partes) != 2:
            raise ValueError(f"{donde}: escribí base y límite (ej.: 1400, 1000)"
                             + ("" if formato else "; el límite solo puede faltar si das los bits de la dirección"))
        base, limite = (_numero(p, donde) for p in partes)
        if limite < 1:
            raise ValueError(f"{donde}: el límite tiene que ser mayor que 0")
        if formato and limite > 2 ** formato["bits_offset"]:
            raise ValueError(f"{donde}: con {formato['bits_offset']} bits de desplazamiento el límite no puede pasar de {2 ** formato['bits_offset']}")
        segmentos.append({"segmento": segmento, "base": base, "limite": limite})
    tabla = {s["segmento"]: (s["base"], s["limite"]) for s in segmentos}
    if formato:
        total, bits_offset = formato["bits_direccion"], formato["bits_offset"]
        traducciones = []
        for numero, direccion in enumerate(_leer_numeros_por_bits(datos, total), start=1):
            if direccion >= 2 ** total:
                raise ValueError(f"dirección {numero}: {direccion} no entra en {total} bits")
            s, d = direccion >> bits_offset, direccion % 2 ** bits_offset
            traducciones.append((direccion, traducir_segmentacion(s, d, tabla)))
    else:
        traducciones = [([s, d], traducir_segmentacion(s, d, tabla)) for s, d in _leer_pares(datos)]
    return {"modo": "segmentacion", "formato": formato, "segmentos": segmentos, **_resultado(traducciones)}


def _formato_segmentacion(datos):
    """VM-40: con los bits de la dirección y del desplazamiento, la dirección es un número que se parte."""
    if datos.get("bits_direccion") in (None, "") or datos.get("bits_offset") in (None, ""):
        return None
    total = _entero(datos, "bits_direccion", "bits de la dirección lógica", None)
    offset = _entero(datos, "bits_offset", "bits del desplazamiento", None)
    if total < 2 or not 1 <= offset < total:
        raise ValueError(f"bits del desplazamiento: tienen que ser entre 1 y {total - 1}, para que quede al menos un bit de segmento")
    return {"bits_direccion": total, "bits_segmento": total - offset, "bits_offset": offset}


def _leer_numeros_por_bits(datos, bits_total):
    """Direcciones sueltas; una tira de 0 y 1 con tantas cifras como bits se lee en binario."""
    partes = [p for p in re.split(r"[,\s]+", str(datos.get("direcciones", "")).strip()) if p]
    if not partes:
        raise ValueError("direcciones: escribí al menos una dirección")
    direcciones = []
    for numero, parte in enumerate(partes, start=1):
        if re.fullmatch(r"[01]+", parte) and len(parte) == bits_total:
            direcciones.append(int(parte, 2))
        elif re.fullmatch(_NUMERO, parte):
            direcciones.append(int(parte, 0))
        else:
            raise ValueError(f"dirección {numero}: '{parte}' no es un número (binario con {bits_total} cifras, decimal o 0x)")
    return direcciones


def _segmentada(datos):
    formato = Formato(*(_entero(datos, f"bits_{parte}", f"bits de {parte}", None) for parte in ("segmento", "pagina", "offset")))
    segmentos = _leer_segmentos_en_memoria(datos.get("segmentos", ""), formato)
    tablas = Tablas(base_segmentos=_entero(datos, "base_segmentos", "dirección de la tabla de segmentos", 1000),
                    entrada_segmento=_entero(datos, "entrada_segmento", "tamaño de una entrada de la tabla de segmentos", 1),
                    entrada_pagina=_entero(datos, "entrada_pagina", "tamaño de una entrada de la tabla de páginas", 1),
                    segmentos={s["segmento"]: Segmento(s["base_paginas"], {p["pagina"]: p["marco"] for p in s["paginas"]})
                               for s in segmentos})
    filas = []
    for numero, direccion in enumerate(_leer_direcciones_por_bits(datos, formato), start=1):
        try:
            recorrido = traducir_segpag(direccion, formato, tablas)
        except ValueError as error:
            raise ValueError(f"dirección {numero}: {str(error).removeprefix('dirección: ')}") from None
        fila = {"logica": direccion, **asdict(recorrido)}
        fila["error"] = recorrido.error.name if recorrido.error else None
        fila["motivo"] = recorrido.error.value if recorrido.error else None
        filas.append(fila)
    validas = sum(1 for f in filas if f["error"] is None)
    return {"modo": "segmentada",
            "formato": {**asdict(formato), "bits_total": formato.bits_total},
            "base_segmentos": tablas.base_segmentos, "entrada_segmento": tablas.entrada_segmento,
            "entrada_pagina": tablas.entrada_pagina, "segmentos": segmentos,
            "calculos": asdict(formato.calculos),
            "direcciones": filas, "validas": validas, "invalidas": len(filas) - validas}


def _leer_segmentos_en_memoria(texto, formato):
    """'10 | 4000 | 6:14, 0:-' -> [{"segmento": 10, "base_paginas": 4000, "paginas": [...]}]."""
    renglones = [r.strip() for r in re.split(r"[\n;]", str(texto)) if r.strip()]
    if not renglones:
        raise ValueError("tabla de segmentos: escribí al menos un segmento (segmento | tabla de páginas en | página:marco)")
    segmentos, vistos = [], set()
    for numero, renglon in enumerate(renglones, start=1):
        donde = f"tabla de segmentos, renglón {numero}"
        partes = [p.strip() for p in renglon.split("|")]
        if len(partes) != 3:
            raise ValueError(f"{donde}: escribí segmento | dónde empieza su tabla de páginas | página:marco (ej.: 10 | 4000 | 6:14)")
        segmento = _numero(partes[0], donde)
        if segmento >= 2 ** formato.bits_segmento:
            raise ValueError(f"{donde}: con {formato.bits_segmento} bits los segmentos van de 0 a {2 ** formato.bits_segmento - 1}")
        if segmento in vistos:
            raise ValueError(f"{donde}: el segmento {segmento} ya está en otro renglón")
        vistos.add(segmento)
        paginas, paginas_vistas = [], set()
        for par in (p for p in re.split(r"[,\s]+", partes[2]) if p):
            coincide = re.fullmatch(rf"({_NUMERO})(?::|=|->|→)({_NUMERO}|-)", par)
            if not coincide:
                raise ValueError(f"{donde}: '{par}' tiene que ser página:marco (ej.: 6:14, o 6:- si no está cargada)")
            pagina = int(coincide.group(1), 0)
            if pagina >= 2 ** formato.bits_pagina:
                raise ValueError(f"{donde}: con {formato.bits_pagina} bits las páginas van de 0 a {2 ** formato.bits_pagina - 1}")
            if pagina in paginas_vistas:
                raise ValueError(f"{donde}: la página {pagina} está dos veces")
            paginas_vistas.add(pagina)
            marco = None if coincide.group(2) == "-" else int(coincide.group(2), 0)
            paginas.append({"pagina": pagina, "marco": marco})
        segmentos.append({"segmento": segmento, "base_paginas": _numero(partes[1], donde), "paginas": paginas})
    return segmentos


def _leer_direcciones_por_bits(datos, formato):
    partes = [p for p in re.split(r"[,\s]+", str(datos.get("direcciones", "")).strip()) if p]
    if not partes:
        raise ValueError("direcciones: escribí al menos una dirección")
    direcciones = []
    for numero, parte in enumerate(partes, start=1):
        if re.fullmatch(r"[01]+", parte) and len(parte) == formato.bits_total:
            direcciones.append(int(parte, 2))
        elif re.fullmatch(_NUMERO, parte):
            direcciones.append(int(parte, 0))
        else:
            raise ValueError(f"dirección {numero}: '{parte}' no es un número (binario con {formato.bits_total} cifras, decimal o 0x)")
    return direcciones


def _potencia_o_entero(valor, nombre):
    """'2^32', '4294967296' o 4294967296 -> 4294967296; vacío -> None."""
    if valor in (None, ""):
        return None
    if isinstance(valor, int) and not isinstance(valor, bool):
        return valor
    texto = str(valor).replace(" ", "")
    coincide = re.fullmatch(r"2\^(\d+)", texto)
    if coincide:
        return 2 ** int(coincide.group(1))
    if texto.isdigit():
        return int(texto)
    raise ValueError(f"{nombre}: escribí un número o una potencia de 2 como 2^32")


def _entero(datos, clave, nombre, defecto):
    valor = datos.get(clave)
    if valor in (None, "") and defecto is not None:
        return defecto
    try:
        return int(str(valor).strip())
    except ValueError:
        raise ValueError(f"{nombre}: tiene que ser un número entero") from None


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
    """'5, 2, -' -> [5, 2, None]; el lugar en la lista es el número de página.
    También 'página:marco' (VM-40): '20:5, 3:-' -> 21 lugares, None en las que no se dieron."""
    partes = [p for p in re.split(r"[,\s]+", str(texto).strip()) if p]
    if not partes:
        raise ValueError(f"{nombre}: escribí el marco de cada página (- si no está en memoria)")
    pares = [re.fullmatch(rf"({_NUMERO})(?::|=|->|→)({_NUMERO}|-)", p) for p in partes]
    if any(pares):
        if not all(pares):
            raise ValueError(f"{nombre}: usá una sola forma: todos los marcos en orden (5, 2, -) o todo como página:marco (20:5)")
        marcos = {}
        for par in pares:
            pagina = int(par.group(1), 0)
            if pagina in marcos:
                raise ValueError(f"{nombre}: la página {pagina} está dos veces")
            marcos[pagina] = None if par.group(2) == "-" else int(par.group(2), 0)
        return [marcos.get(p) for p in range(max(marcos) + 1)]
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
        "datos": {"modo": "paginacion", "tamanio_pagina": 4096, "bits_direccion": 16, "paginas": "3, 7, -, 1",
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
        "nombre": "Segmentación: ejercicio 14 del TP 4",
        "datos": {"modo": "segmentacion", "segmentos": "660, 248\n1752, 422\n222, 198\n996, 604",
                  "direcciones": "(0, 198), (2, 156), (1, 530), (3, 444), (0, 222)"},
        "conclusion": ("Para cada dirección se busca el segmento, se compara el desplazamiento con la longitud y se "
                       "suma la dirección de comienzo: (0, 198) va a 660 + 198 = 858 y (3, 444) a 996 + 444 = 1440. "
                       "(1, 530) es un fallo de segmento: el segmento 1 mide 422 y 530 se pasa."),
    },
    {
        "nombre": "Segmentación paginada: el ejercicio de la práctica",
        "datos": {"modo": "segmentada", "bits_segmento": 4, "bits_pagina": 3, "bits_offset": 9,
                  "base_segmentos": 1000, "entrada_segmento": 3, "entrada_pagina": 2,
                  "segmentos": "10 | 4000 | 6:14",
                  "direcciones": "1010110000111010, 1010000000000101, 0011000000000000"},
        "conclusion": ("La dirección se parte por bits: segmento 1010 = 10, página 110 = 6, offset 000111010 = 58. "
                       "Cada entrada de la tabla de segmentos ocupa 3 palabras, así que la del segmento 10 está en "
                       "1000 + 10 × 3 = 1030 y dice que su tabla de páginas empieza en 4000; la de la página 6 está en "
                       "4000 + 6 × 2 = 4012 y dice marco 14. La física es el marco pegado al offset: "
                       "1110 | 000111010 = 14 × 512 + 58 = 7226. Supuestos: las direcciones 1000 y 4000 y el marco 14. "
                       "Las otras dos direcciones muestran una página y un segmento que no están cargados."),
    },
]


def calcular_tasa_tlb(datos):
    """VM-41: POST /api/tasa-tlb con t_tlb, t_mem, objetivo (aceptan coma decimal) e incluye_dato."""
    try:
        valores = {}
        for clave, nombre in (("t_tlb", "tiempo de la TLB"), ("t_mem", "tiempo de memoria"), ("objetivo", "objetivo")):
            try:
                valores[clave] = float(str(datos.get(clave)).replace(",", "."))
            except ValueError:
                raise ValueError(f"{nombre}: tiene que ser un número") from None
        incluye = datos.get("incluye_dato", True) not in (False, "false", "no", 0)
        h = tasa_aciertos_necesaria(**valores, incluye_dato=incluye)
        return {**valores, "incluye_dato": incluye, "h": h}
    except ValueError as error:
        return {"error": str(error)}


def ejemplos_tablas():
    return [dict(e) for e in EJEMPLOS_TABLAS]
