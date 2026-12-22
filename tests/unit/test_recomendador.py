"""Pruebas unitarias del recomendador (R02b), sin base de datos."""

from logica.recomendador import MAXIMO_RECOMENDACIONES, MENSAJE_SIN_RECOMENDACIONES


def titulo(id_, genero="Ciencia ficción"):
    """Crea un título de prueba."""
    return {"id": id_, "nombre": f"Título {id_}", "genero": genero}


def test_excluir_vistos_de_recomendaciones(recomendador):
    catalogo = [titulo(1), titulo(2), titulo(3), titulo(4)]
    lista = recomendador.recomendar(catalogo, {"Ciencia ficción"}, ids_vistos={1, 2})
    assert [t["id"] for t in lista] == [3, 4]


def test_solo_recomienda_los_generos_del_usuario(recomendador):
    catalogo = [titulo(1, "Comedia"), titulo(2, "Ciencia ficción")]
    lista = recomendador.recomendar(catalogo, {"Ciencia ficción"}, ids_vistos=set())
    assert [t["id"] for t in lista] == [2]


def test_recomienda_como_maximo_10_titulos(recomendador):
    catalogo = [titulo(i) for i in range(1, 16)]
    lista = recomendador.recomendar(catalogo, {"Ciencia ficción"}, ids_vistos=set())
    assert len(lista) == MAXIMO_RECOMENDACIONES


def test_sin_recomendaciones_nuevas(recomendador):
    catalogo = [titulo(1), titulo(2)]
    lista = recomendador.recomendar(catalogo, {"Ciencia ficción"}, ids_vistos={1, 2})
    assert lista == []
    assert recomendador.mensaje(lista) == MENSAJE_SIN_RECOMENDACIONES
