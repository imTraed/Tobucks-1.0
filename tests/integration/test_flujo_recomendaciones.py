"""Flujo crítico: ver un título y que deje de recomendarse (servicio + reglas + SQLite)."""

import sqlite3

import pytest

from logica.excepciones import DatoInvalido, TituloNoEncontrado
from logica.repositorio import RepositorioTobucks

SINOPSIS = "Sinopsis de prueba."
GENEROS = {"Ciencia ficción"}


@pytest.mark.integration
def test_registrar_titulo_valido(servicio, repo):
    titulo_id = servicio.registrar_titulo("Interestelar", "Ciencia ficción", 2014, SINOPSIS)

    guardado = repo.buscar_titulo(titulo_id)

    assert guardado["nombre"] == "Interestelar"
    assert len(repo.listar_titulos()) == 1


@pytest.mark.integration
def test_reproduccion_registra_historial(servicio, repo):
    coco = servicio.registrar_titulo("Coco", "Animación", 2017, SINOPSIS)

    registrado = servicio.reproducir(usuario_id=1, titulo_id=coco, segundos=60)

    assert registrado is True
    assert repo.historial(1) == [{"titulo_id": coco, "fecha": "2026-12-22 10:00"}]


@pytest.mark.integration
def test_titulo_visto_deja_de_recomendarse(servicio):
    a = servicio.registrar_titulo("Interestelar", "Ciencia ficción", 2014, SINOPSIS)
    b = servicio.registrar_titulo("Dune", "Ciencia ficción", 2021, SINOPSIS)

    servicio.reproducir(usuario_id=1, titulo_id=a, segundos=90)
    respuesta = servicio.recomendaciones(1, GENEROS)

    assert [t["id"] for t in respuesta["titulos"]] == [b]


@pytest.mark.integration
def test_eliminar_titulo_sale_de_recomendaciones(servicio):
    a = servicio.registrar_titulo("Interestelar", "Ciencia ficción", 2014, SINOPSIS)

    servicio.eliminar_titulo(a)
    respuesta = servicio.recomendaciones(1, GENEROS)

    assert respuesta["titulos"] == []
    assert respuesta["mensaje"] == "No hay nuevas recomendaciones"


@pytest.mark.integration
def test_reproducir_titulo_eliminado_no_ensucia_el_historial(servicio, repo):
    a = servicio.registrar_titulo("Interestelar", "Ciencia ficción", 2014, SINOPSIS)
    servicio.eliminar_titulo(a)

    with pytest.raises(TituloNoEncontrado):
        servicio.reproducir(usuario_id=1, titulo_id=a, segundos=120)

    assert repo.historial(1) == []


@pytest.mark.integration
def test_titulo_invalido_no_se_guarda(servicio, repo):
    with pytest.raises(DatoInvalido):
        servicio.registrar_titulo("", "Ciencia ficción", 2014, SINOPSIS)

    assert repo.listar_titulos() == []


@pytest.mark.integration
def test_repositorio_cierra_la_conexion(tmp_path):
    repo = RepositorioTobucks(tmp_path / "cierre.db")

    repo.cerrar()

    with pytest.raises(sqlite3.ProgrammingError):
        repo.listar_titulos()
