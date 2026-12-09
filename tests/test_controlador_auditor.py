"""T19 · Ventanas del Auditor: cumplimiento (10) y registro de auditoría (11), con el servidor real."""
import pytest
from fastapi.testclient import TestClient
from PySide6.QtCore import QSettings

from cliente.controlador.auditor import ControladorAuditor
from cliente.modelo.api import ClienteApi
from cliente.modelo.sesion import Sesion
from cliente.vista.ventana_base import VentanaBase
from servidor.api.main import app
from tests.conftest import CLAVE, CORREOS


@pytest.fixture(autouse=True)
def ajustes_limpios(qapp):
    QSettings("AUREA AUDIT", "AUREA Sentinel").clear()


def cliente(correo):
    api = ClienteApi(url="http://testserver", http=TestClient(app))
    datos = api.login(correo, CLAVE)
    api.usar_token(datos["token"])
    return api, Sesion.desde_respuesta(datos)


@pytest.fixture
def auditor(qapp, central):
    api, sesion = cliente(CORREOS["beatriz"])
    ventana = VentanaBase(sesion, "testserver")
    ventana.show()
    control = ControladorAuditor(api, sesion, ventana, periodo_ms=3_600_000)
    yield api, ventana, control
    control.detener()
    ventana.close()


def test_abre_en_la_ventana_de_cumplimiento(auditor):
    api, ventana, control = auditor
    assert ventana.contenido.currentWidget() is control.cumplimiento


def test_cumplimiento_muestra_la_integridad_del_registro(auditor):
    api, ventana, control = auditor
    assert control.cumplimiento.ind_integridad.cifra.text() == "✓ Verificada"


def test_cambiar_a_registro_carga_eventos_y_verifica(auditor):
    api, ventana, control = auditor
    ventana.mostrar("registro")
    assert control.registro.tabla.rowCount() > 0
    assert "íntegra" in control.registro.texto_banner.text()


def test_cambiar_a_sensores_carga_el_inventario(auditor):
    api, ventana, control = auditor
    ventana.mostrar("sensores")
    assert control.sensores.sensor.count() == 36
