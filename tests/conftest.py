"""Datos de prueba compartidos: cada prueba recibe los suyos, nuevos."""

import pytest

from logica.recomendador import Recomendador
from logica.reglas import ReglasCatalogo, ReglasHistorial, ReglasSolicitud
from logica.repositorio import RepositorioTobucks
from logica.servicio import ServicioTobucks

FECHA_FIJA = "2026-12-22 10:00"


@pytest.fixture
def reglas_catalogo():
    """Reglas del catálogo."""
    return ReglasCatalogo()


@pytest.fixture
def reglas_historial():
    """Reglas del historial."""
    return ReglasHistorial()


@pytest.fixture
def reglas_solicitud():
    """Reglas de las solicitudes."""
    return ReglasSolicitud()


@pytest.fixture
def recomendador():
    """Recomendador sin base de datos."""
    return Recomendador()


@pytest.fixture
def repo(tmp_path):
    """Una base de datos temporal y vacía para cada prueba; se cierra al terminar."""
    repositorio = RepositorioTobucks(tmp_path / "prueba.db")
    yield repositorio
    repositorio.cerrar()


@pytest.fixture
def servicio(repo, reglas_catalogo, reglas_historial, recomendador):
    """Servicio real unido a la base de datos temporal y a un reloj fijo."""
    return ServicioTobucks(repo, reglas_catalogo, reglas_historial, recomendador, lambda: FECHA_FIJA)
