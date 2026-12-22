"""Pruebas unitarias de las reglas: particiones y valores límite."""

import pytest

from logica.excepciones import DatoInvalido

SINOPSIS = "Un viaje espacial para salvar a la humanidad."


# R02a · «visto» desde 60 s: partición válida >= 60, inválida < 60; límites 59, 60, 61
@pytest.mark.parametrize("segundos", [60, 61, 7200])
def test_reproduccion_de_60_s_o_mas_cuenta_como_visto(reglas_historial, segundos):
    resultado = reglas_historial.cuenta_como_visto(segundos)
    assert resultado is True


@pytest.mark.parametrize("segundos", [0, 30, 59])
def test_reproduccion_menor_a_60_s_no_cuenta_como_visto(reglas_historial, segundos):
    resultado = reglas_historial.cuenta_como_visto(segundos)
    assert resultado is False


def test_segundos_negativos_son_invalidos(reglas_historial):
    with pytest.raises(DatoInvalido):
        reglas_historial.cuenta_como_visto(-1)


# R01a · año del título de 1888 a 2026; límites 1887, 1888, 2026, 2027
@pytest.mark.parametrize("anio", [1888, 2014, 2026])
def test_titulo_con_anio_valido_se_acepta(reglas_catalogo, anio):
    reglas_catalogo.validar_titulo("Interestelar", "Ciencia ficción", anio, SINOPSIS)


@pytest.mark.parametrize("anio", [1887, 2027])
def test_titulo_con_anio_fuera_de_rango_se_rechaza(reglas_catalogo, anio):
    with pytest.raises(DatoInvalido):
        reglas_catalogo.validar_titulo("Interestelar", "Ciencia ficción", anio, SINOPSIS)


@pytest.mark.parametrize("nombre", ["", "   "])
def test_registrar_titulo_sin_nombre(reglas_catalogo, nombre):
    with pytest.raises(DatoInvalido, match="El título es obligatorio"):
        reglas_catalogo.validar_titulo(nombre, "Ciencia ficción", 2014, SINOPSIS)


def test_titulo_sin_genero_se_rechaza(reglas_catalogo):
    with pytest.raises(DatoInvalido):
        reglas_catalogo.validar_titulo("Interestelar", "", 2014, SINOPSIS)


def test_sinopsis_de_501_caracteres_se_rechaza(reglas_catalogo):
    with pytest.raises(DatoInvalido):
        reglas_catalogo.validar_titulo("Interestelar", "Ciencia ficción", 2014, "x" * 501)


# R04 · comentario de la solicitud de 0 a 300 caracteres; límites 300 y 301
@pytest.mark.parametrize("largo", [0, 300])
def test_solicitud_con_comentario_hasta_300_se_acepta(reglas_solicitud, largo):
    reglas_solicitud.validar_solicitud("Dune", "x" * largo)


def test_solicitud_con_comentario_de_301_se_rechaza(reglas_solicitud):
    with pytest.raises(DatoInvalido):
        reglas_solicitud.validar_solicitud("Dune", "x" * 301)


def test_solicitud_sin_nombre_se_rechaza(reglas_solicitud):
    with pytest.raises(DatoInvalido):
        reglas_solicitud.validar_solicitud(" ", "Por favor agréguenla")
