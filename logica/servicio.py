"""Coordina reglas, recomendador y base de datos (flujo «ver y recomendar»)."""

from logica.excepciones import TituloNoEncontrado


class ServicioTobucks:
    """Une las piezas: no tiene reglas propias, solo coordina."""

    def __init__(self, repo, reglas_catalogo, reglas_historial, recomendador, reloj):
        """Recibe sus dependencias para poder probarlas juntas o por separado."""
        self.repo = repo
        self.reglas_catalogo = reglas_catalogo
        self.reglas_historial = reglas_historial
        self.recomendador = recomendador
        self.reloj = reloj

    def registrar_titulo(self, nombre, genero, anio, sinopsis):
        """Valida y guarda un título; devuelve su id."""
        self.reglas_catalogo.validar_titulo(nombre, genero, anio, sinopsis)
        titulo_id = self.repo.agregar_titulo(nombre, genero, anio, sinopsis)
        return titulo_id

    def eliminar_titulo(self, titulo_id):
        """Elimina un título existente del catálogo."""
        if self.repo.buscar_titulo(titulo_id) is None:
            raise TituloNoEncontrado("El título no existe")
        self.repo.eliminar_titulo(titulo_id)

    def reproducir(self, usuario_id, titulo_id, segundos):
        """Registra en el historial si la reproducción cuenta como «visto»."""
        if self.repo.buscar_titulo(titulo_id) is None:
            raise TituloNoEncontrado("El título no existe")
        registrado = False
        if self.reglas_historial.cuenta_como_visto(segundos):
            self.repo.registrar_visto(usuario_id, titulo_id, self.reloj())
            registrado = True
        return registrado

    def recomendaciones(self, usuario_id, generos):
        """Devuelve las recomendaciones del usuario y el aviso si no hay."""
        titulos = self.repo.listar_titulos()
        vistos = self.repo.ids_vistos(usuario_id)
        lista = self.recomendador.recomendar(titulos, generos, vistos)
        respuesta = {"titulos": lista, "mensaje": self.recomendador.mensaje(lista)}
        return respuesta
