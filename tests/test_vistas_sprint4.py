"""T20 · Ventanas en pantallas de distinto tamaño: fallos encontrados al probar las 3 resoluciones."""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from PySide6.QtWidgets import QScrollArea

from cliente.controlador.administrador import ControladorAdministrador
from cliente.controlador.auditor import ControladorAuditor
from cliente.controlador.supervisor import ControladorSupervisor
from cliente.controlador.tecnico import ControladorTecnico
from cliente.modelo.api import ClienteApi
from cliente.modelo.sesion import Sesion
from cliente.vista import estilos
from cliente.vista.graficas import COLOR_BARRA_ALARMA, COLOR_BARRA_AVISO, BarraUmbrales
from cliente.vista.usuarios import DialogoCuenta
from cliente.vista.ventana_base import VentanaBase
from servidor.api.main import app
from tests.conftest import CLAVE, CORREOS

RESOLUCIONES = [(1280, 720), (1920, 1080), (2560, 1440)]


@pytest.fixture
def abrir(qapp, central):
    abiertas = []

    def _abrir(nombre, controlador):
        api = ClienteApi(url="http://testserver", http=TestClient(app))
        datos = api.login(CORREOS[nombre], CLAVE)
        api.usar_token(datos["token"])
        sesion = Sesion.desde_respuesta(datos)
        ventana = VentanaBase(sesion, "testserver")
        ventana.show()
        control = controlador(api, sesion, ventana, periodo_ms=3_600_000)
        abiertas.append((ventana, control))
        return ventana, control
    yield _abrir
    for ventana, control in abiertas:
        control.detener()
        ventana.close()


@pytest.mark.parametrize("ancho, alto", RESOLUCIONES)
@pytest.mark.parametrize("nombre, controlador", [("laura", ControladorSupervisor), ("diego", ControladorTecnico),
                                                 ("beatriz", ControladorAuditor), ("alvaro", ControladorAdministrador)])
def test_ninguna_ventana_necesita_scroll_horizontal(qapp, abrir, nombre, controlador, ancho, alto):
    ventana, _ = abrir(nombre, controlador)
    ventana.resize(ancho, alto)
    for clave in ventana._secciones:
        ventana.mostrar(clave)
        qapp.processEvents()
        assert (ventana.width(), ventana.height()) == (ancho, alto)
        assert ventana.menu.width() == (estilos.ANCHO_MENU_REDUCIDO if ancho < 1366 else estilos.ANCHO_MENU)
        assert ventana.cabecera.pildora.isVisible() and ventana.barra.isVisible()
        for zona in ventana.contenido.currentWidget().findChildren(QScrollArea):
            assert zona.horizontalScrollBar().maximum() == 0, clave


@pytest.mark.parametrize("ancho", [1280, 1920])
def test_se_puede_cerrar_sesion_con_el_menu_completo_y_con_el_de_iconos(qapp, ancho):
    expira = datetime.now(timezone.utc) + timedelta(minutes=15)
    ventana = VentanaBase(Sesion.desde_respuesta({
        "token": "t", "expira_en": expira.isoformat(),
        "usuario": {"id": 1, "nombre": "Beatriz Lara Quintana", "correo": "x@cn.es", "rol": "auditor", "area": None,
                    "supervisor": None}}), "127.0.0.1")
    ventana.resize(ancho, 800)
    ventana.show()
    avisos = []
    ventana.cierre_pedido.connect(lambda: avisos.append(1))
    assert ventana.menu.boton_salir.isVisible()
    ventana.menu.boton_salir.click()
    assert avisos == [1]
    ventana.close()


def test_la_barra_no_pinta_zonas_de_umbrales_que_no_existen(qapp):
    barra = BarraUmbrales()
    barra.poner({"aviso_bajo": None, "alarma_bajo": None, "aviso_alto": 327.0, "alarma_alto": 330.0}, 325.4)
    _, alto = barra.extremos()
    assert barra.zonas() == [(327.0, 330.0, COLOR_BARRA_AVISO), (330.0, alto, COLOR_BARRA_ALARMA)]
    barra.poner({"aviso_bajo": 45.0, "alarma_bajo": 40.0, "aviso_alto": None, "alarma_alto": None}, 50.0)
    bajo, _ = barra.extremos()
    assert barra.zonas() == [(bajo, 40.0, COLOR_BARRA_ALARMA), (40.0, 45.0, COLOR_BARRA_AVISO)]


@pytest.mark.parametrize("nombre, controlador", [("laura", ControladorSupervisor), ("diego", ControladorTecnico)])
def test_el_historico_se_abre_ya_con_datos_desde_el_menu(abrir, nombre, controlador):
    ventana, control = abrir(nombre, controlador)
    ventana.mostrar("historico")
    assert control.historico.kpi_media.cifra.text() != "—" and control.historico.tabla.rowCount() > 0


def test_el_periodo_personalizado_cabe_en_un_portatil_pequeno(qapp, abrir):
    ventana, control = abrir("laura", ControladorSupervisor)
    ventana.resize(1280, 720)
    ventana.mostrar("historico")
    control.historico._botones_periodo["personalizado"].click()
    qapp.processEvents()
    assert control.historico.desde.isVisible()
    assert control.historico.findChildren(QScrollArea)[0].horizontalScrollBar().maximum() == 0


def test_el_nombre_de_los_tecnicos_se_lee_entero_en_un_portatil_pequeno(qapp, abrir):
    ventana, control = abrir("laura", ControladorSupervisor)
    ventana.resize(1280, 720)
    ventana.mostrar("equipo")
    qapp.processEvents()
    tabla = control.equipo.tabla_equipo
    assert tabla.columnWidth(0) >= tabla.sizeHintForColumn(0)


def test_el_historico_del_auditor_se_abre_con_datos_y_sin_exportar(abrir):
    ventana, control = abrir("beatriz", ControladorAuditor)
    ventana.mostrar("sensores")
    assert control.sensores.kpi_media.cifra.text() != "—"
    assert control.sensores.boton_csv.isHidden()


def test_editar_una_cuenta_conserva_su_rol_si_no_se_cambia(abrir):
    _, control = abrir("alvaro", ControladorAdministrador)
    vista = control.usuarios
    for cuenta in vista._cuentas:
        datos = DialogoCuenta(vista._supervisores, editar=True, cuenta=cuenta).datos()
        assert datos["rol"] == cuenta["rol"] and datos["estado"] is None
        if cuenta["rol"] == "supervisor":
            assert datos["area"] == cuenta["area"]
        if cuenta["rol"] == "tecnico":
            assert datos["supervisor_id"] == next(s["id"] for s in vista._supervisores
                                                  if s["nombre"] == cuenta["supervisor"])


def test_el_refresco_automatico_respeta_el_filtro_de_cuentas(abrir):
    _, control = abrir("alvaro", ControladorAdministrador)
    control.usuarios._filtros["auditor"].click()
    filtradas = control.usuarios.tabla.rowCount()
    control._al_tic()
    assert control.usuarios.tabla.rowCount() == filtradas
    assert {c["rol"] for c in control.usuarios._cuentas} == {"auditor"}


def test_mirar_mi_actividad_no_deja_accesos_denegados(abrir, conexion):
    ventana, control = abrir("alvaro", ControladorAdministrador)
    ventana.mostrar("registro")
    assert conexion.execute("SELECT count(*) AS n FROM evento_auditoria WHERE accion = 'acceso_denegado'"
                            ).fetchone()["n"] == 0
    control.registro.campo_busqueda.setText("no existe")
    control.registro.buscar.emit("no existe")
    assert control.registro.tabla.rowCount() == 0
