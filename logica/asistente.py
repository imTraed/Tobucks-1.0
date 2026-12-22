"""Asistente de sugerencias que usa un servicio externo de IA (R03)."""

from logica.excepciones import AsistenteNoDisponible, DatoInvalido

MAXIMO_SUGERENCIAS = 5


class AsistenteIA:
    """Pide sugerencias a la IA y deja solo títulos que existen en el catálogo."""

    def __init__(self, cliente_ia):
        """Recibe el cliente de IA para poder reemplazarlo por un Mock en las pruebas."""
        self.cliente_ia = cliente_ia

    def sugerir(self, texto, nombres_catalogo):
        """Devuelve de 1 a 5 nombres sugeridos que están en el catálogo."""
        if not texto or not texto.strip():
            raise DatoInvalido("Escriba qué desea ver")
        try:
            propuestas = self.cliente_ia.sugerir(texto)
        except ConnectionError as error:
            raise AsistenteNoDisponible("El asistente no está disponible") from error
        sugerencias = []
        for nombre in propuestas:
            if nombre in nombres_catalogo and len(sugerencias) < MAXIMO_SUGERENCIAS:
                sugerencias.append(nombre)
        return sugerencias
