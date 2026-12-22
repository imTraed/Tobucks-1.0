"""Guarda títulos e historial en SQLite."""

import sqlite3


class RepositorioTobucks:
    """Acceso a la base de datos del catálogo y del historial."""

    def __init__(self, ruta):
        """Abre (o crea) la base de datos en la ruta indicada."""
        self.conexion = sqlite3.connect(ruta)
        self.conexion.row_factory = sqlite3.Row
        self.conexion.execute(
            "CREATE TABLE IF NOT EXISTS titulos ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, genero TEXT, "
            "anio INTEGER, sinopsis TEXT)"
        )
        self.conexion.execute(
            "CREATE TABLE IF NOT EXISTS historial ("
            "usuario_id INTEGER, titulo_id INTEGER, fecha TEXT)"
        )
        self.conexion.commit()

    def agregar_titulo(self, nombre, genero, anio, sinopsis):
        """Inserta un título y devuelve su id."""
        cursor = self.conexion.execute(
            "INSERT INTO titulos (nombre, genero, anio, sinopsis) VALUES (?, ?, ?, ?)",
            (nombre, genero, anio, sinopsis),
        )
        self.conexion.commit()
        return cursor.lastrowid

    def eliminar_titulo(self, titulo_id):
        """Borra un título del catálogo."""
        self.conexion.execute("DELETE FROM titulos WHERE id = ?", (titulo_id,))
        self.conexion.commit()

    def buscar_titulo(self, titulo_id):
        """Devuelve el título como diccionario, o None si no existe."""
        fila = self.conexion.execute(
            "SELECT * FROM titulos WHERE id = ?", (titulo_id,)
        ).fetchone()
        titulo = dict(fila) if fila else None
        return titulo

    def listar_titulos(self):
        """Devuelve todos los títulos del catálogo."""
        filas = self.conexion.execute("SELECT * FROM titulos ORDER BY id").fetchall()
        titulos = [dict(fila) for fila in filas]
        return titulos

    def registrar_visto(self, usuario_id, titulo_id, fecha):
        """Agrega una fila al historial del usuario."""
        self.conexion.execute(
            "INSERT INTO historial (usuario_id, titulo_id, fecha) VALUES (?, ?, ?)",
            (usuario_id, titulo_id, fecha),
        )
        self.conexion.commit()

    def historial(self, usuario_id):
        """Devuelve el historial del usuario (titulo_id y fecha)."""
        filas = self.conexion.execute(
            "SELECT titulo_id, fecha FROM historial WHERE usuario_id = ?", (usuario_id,)
        ).fetchall()
        registros = [dict(fila) for fila in filas]
        return registros

    def ids_vistos(self, usuario_id):
        """Devuelve el conjunto de ids de títulos que el usuario ya vio."""
        ids = {registro["titulo_id"] for registro in self.historial(usuario_id)}
        return ids

    def cerrar(self):
        """Cierra la conexión con la base de datos."""
        self.conexion.close()
