"""Arma la lista de recomendaciones de un usuario (R02b)."""

MAXIMO_RECOMENDACIONES = 10
MENSAJE_SIN_RECOMENDACIONES = "No hay nuevas recomendaciones"


class Recomendador:
    """Filtra el catálogo por géneros y quita lo que el usuario ya vio."""

    def recomendar(self, titulos, generos, ids_vistos):
        """Devuelve hasta 10 títulos de esos géneros que no estén en el historial."""
        resultado = []
        for titulo in titulos:
            es_del_genero = titulo["genero"] in generos
            ya_visto = titulo["id"] in ids_vistos
            if es_del_genero and not ya_visto and len(resultado) < MAXIMO_RECOMENDACIONES:
                resultado.append(titulo)
        return resultado

    def mensaje(self, recomendaciones):
        """Devuelve el aviso para la pantalla cuando la lista queda vacía."""
        texto = ""
        if not recomendaciones:
            texto = MENSAJE_SIN_RECOMENDACIONES
        return texto
