"""TLB: caché de traducciones página -> marco, con reemplazo FIFO o LRU (VM-17, VM-22)."""

POLITICAS = ("FIFO", "LRU")


class TLB:
    def __init__(self, capacidad, politica):
        if capacidad < 1:
            raise ValueError("TLB: tiene que tener al menos 1 entrada")
        if politica not in POLITICAS:
            raise ValueError(f"reemplazo de la TLB: '{politica}' no existe (opciones: FIFO, LRU)")
        self._politica = politica
        self._entradas = [None] * capacidad      # (página, marco) en cada lugar, o None
        self._orden = []                         # páginas de la más vieja a la más nueva

    @property
    def entradas(self):
        return tuple(self._entradas)

    def _lugar(self, pagina):
        for i, entrada in enumerate(self._entradas):
            if entrada is not None and entrada[0] == pagina:
                return i
        return None

    def buscar(self, pagina):
        """Devuelve el marco si la traducción está (acierto) o None (fallo)."""
        i = self._lugar(pagina)
        if i is None:
            return None
        if self._politica == "LRU":              # usarla la vuelve la más nueva
            self._orden.remove(pagina)
            self._orden.append(pagina)
        return self._entradas[i][1]

    def agregar(self, pagina, marco):
        """Agrega la traducción; devuelve la página que salió de la TLB, o None si había lugar."""
        sale = None
        if None in self._entradas:
            i = self._entradas.index(None)
        else:
            sale = self._orden.pop(0)
            i = self._lugar(sale)
        self._entradas[i] = (pagina, marco)
        self._orden.append(pagina)
        return sale

    def invalidar(self, pagina):
        """Borra la traducción de una página que salió de memoria. Devuelve si estaba."""
        i = self._lugar(pagina)
        if i is None:
            return False
        self._entradas[i] = None
        self._orden.remove(pagina)
        return True