"""Reglas del negocio de TOBUCKS (sin base de datos ni servicios externos)."""

from logica.excepciones import DatoInvalido

ANIO_MINIMO = 1888
ANIO_MAXIMO = 2026
SINOPSIS_MAXIMA = 500
COMENTARIO_MAXIMO = 300
SEGUNDOS_PARA_VISTO = 60


class ReglasCatalogo:
    """Valida los datos de un título antes de guardarlo (R01a)."""

    def validar_titulo(self, nombre, genero, anio, sinopsis):
        """Lanza DatoInvalido si algún campo no cumple la regla."""
        if not nombre or not nombre.strip():
            raise DatoInvalido("El título es obligatorio")
        if not genero or not genero.strip():
            raise DatoInvalido("El género es obligatorio")
        if anio < ANIO_MINIMO or anio > ANIO_MAXIMO:
            raise DatoInvalido(f"El año debe estar entre {ANIO_MINIMO} y {ANIO_MAXIMO}")
        if len(sinopsis) > SINOPSIS_MAXIMA:
            raise DatoInvalido(f"La sinopsis admite hasta {SINOPSIS_MAXIMA} caracteres")


class ReglasHistorial:
    """Decide cuándo una reproducción cuenta como «visto» (R02a)."""

    def cuenta_como_visto(self, segundos):
        """Devuelve True si se reprodujo al menos 60 segundos."""
        if segundos < 0:
            raise DatoInvalido("Los segundos no pueden ser negativos")
        visto = segundos >= SEGUNDOS_PARA_VISTO
        return visto


class ReglasSolicitud:
    """Valida una solicitud de título que no está en el catálogo (R04)."""

    def validar_solicitud(self, nombre, comentario):
        """Lanza DatoInvalido si falta el nombre o el comentario es muy largo."""
        if not nombre or not nombre.strip():
            raise DatoInvalido("El nombre del título es obligatorio")
        if len(comentario) > COMENTARIO_MAXIMO:
            raise DatoInvalido(f"El comentario admite hasta {COMENTARIO_MAXIMO} caracteres")
