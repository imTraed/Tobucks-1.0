"""Errores propios de las reglas de TOBUCKS."""


class DatoInvalido(Exception):
    """Un dato no cumple una regla del negocio."""


class TituloNoEncontrado(Exception):
    """El título pedido no existe en el catálogo."""


class AsistenteNoDisponible(Exception):
    """El servicio externo de IA no respondió."""
