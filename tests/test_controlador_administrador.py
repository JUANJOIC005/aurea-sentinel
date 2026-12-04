"""T19 · Ventanas del Administrador: usuarios y roles (12) y sensores y umbrales (13), servidor real."""
import pytest
from fastapi.testclient import TestClient
from PySide6.QtCore import QSettings

from cliente.controlador.administrador import ControladorAdministrador
from cliente.modelo.api import ClienteApi
from cliente.modelo.sesion import Sesion
from cliente.vista.ventana_base import VentanaBase
from servidor.api.main import app
from tests import ayudas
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
def admin(qapp, central, conexion):
    secreto = ayudas.activar_2fa(conexion, central["alvaro"])
    api, sesion = cliente(CORREOS["alvaro"])
    ventana = VentanaBase(sesion, "testserver")
    ventana.show()
    control = ControladorAdministrador(api, sesion, ventana, periodo_ms=3_600_000)
    yield api, ventana, control, secreto
    control.detener()
    ventana.close()


def test_abre_en_usuarios_y_roles(admin):
    api, ventana, control, secreto = admin
    assert ventana.contenido.currentWidget() is control.usuarios


def test_ve_los_vinculos_del_equipo(admin):
    api, ventana, control, secreto = admin
    areas = api.admin_vinculos()
    tecnicos_a1 = next(e["tecnicos"] for e in areas["A1"] if e["supervisor"] == "Laura Méndez Ortiz")
    assert set(tecnicos_a1) == {"Diego Paredes Luna", "Nuria Vega Santos"}
    assert control.usuarios._rejilla_vinculos.count() > 0


def test_aprobar_una_solicitud(admin, crear_usuario):
    api, ventana, control, secreto = admin
    nuevo = crear_usuario("Marcos Gil Arroyo", "marcos.gil@cn-valdecierzo.es", "auditor", None, estado="pendiente")
    control.refrescar_usuarios()
    assert any(c["id"] == nuevo for c in api.admin_solicitudes())
    control.aprobar_cuenta(nuevo)
    assert not any(c["id"] == nuevo for c in api.admin_solicitudes())


def test_cambiar_a_sensores_carga_el_inventario(admin):
    api, ventana, control, secreto = admin
    ventana.mostrar("sensores")
    assert control.sensores.tabla.rowCount() == 36


def test_elegir_sensor_muestra_sus_umbrales(admin):
    api, ventana, control, secreto = admin
    ventana.mostrar("sensores")
    control.elegir_sensor("TE-101")
    assert control.sensores.titulo_sensor.text() == "Editar umbrales · TE-101"


def test_crear_sensor_desde_el_controlador(admin):
    api, ventana, control, secreto = admin
    ventana.mostrar("sensores")
    datos = {"tag": "TE-501", "nombre": "Sensor de prueba", "magnitud": "Temperatura", "unidad": "°C",
            "area": "A1", "valor_nominal": 300.0, "min_fisico": 0.0, "max_fisico": 400.0,
            "aviso_alto": 320.0, "alarma_alto": 330.0, "justificacion": "Sensor nuevo instalado en A1."}
    control.crear_sensor(datos, ayudas.codigo_de(secreto))
    assert "TE-501" in {s["tag"] for s in api.sensores_inventario()}


def test_guardar_umbrales_desde_el_controlador(admin):
    api, ventana, control, secreto = admin
    ventana.mostrar("sensores")
    control.elegir_sensor("TE-101")
    control.guardar_umbrales("TE-101", {"aviso_alto": 329.0, "justificacion": "Ajuste de prueba tras revisión."},
                             ayudas.codigo_de(secreto))
    assert control.sensores.mensaje.isVisible()


def test_mi_actividad_muestra_mis_eventos(admin):
    api, ventana, control, secreto = admin
    ventana.mostrar("registro")
    assert control.registro.tabla.rowCount() > 0
