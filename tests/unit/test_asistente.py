"""Pruebas del asistente de IA con un objeto simulado (Mock)."""

from unittest.mock import Mock

import pytest

from logica.asistente import AsistenteIA
from logica.excepciones import AsistenteNoDisponible

CATALOGO = {"Interestelar", "Coco", "Dune"}


def test_asistente_solo_sugiere_titulos_del_catalogo():
    cliente_ia = Mock()
    cliente_ia.sugerir.return_value = ["Interestelar", "Película que no tenemos", "Dune"]
    asistente = AsistenteIA(cliente_ia)

    sugerencias = asistente.sugerir("algo de viajes espaciales", CATALOGO)

    assert sugerencias == ["Interestelar", "Dune"]
    cliente_ia.sugerir.assert_called_once_with("algo de viajes espaciales")


def test_asistente_sin_conexion_avisa_que_no_esta_disponible():
    cliente_ia = Mock()
    cliente_ia.sugerir.side_effect = ConnectionError
    asistente = AsistenteIA(cliente_ia)

    with pytest.raises(AsistenteNoDisponible):
        asistente.sugerir("una comedia", CATALOGO)
