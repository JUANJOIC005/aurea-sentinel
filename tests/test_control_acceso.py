"""Control del acceso principal: cámara CAM-01 y barrera (servidor, permisos, auditoría y ventana)."""
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from cliente.controlador.control_acceso import ControladorControlAcceso
from cliente.modelo.api import ClienteApi
from cliente.modelo.menus import secciones_de
from cliente.modelo.sesion import Sesion
from cliente.vista.control_acceso import ANGULO_SUBIDA, CamaraSimulada
from cliente.vista.ventana_base import VentanaBase
from servidor import auditoria
from servidor.api.main import app
from tests import ayudas
from tests.conftest import CLAVE, CORREOS

SARA = "sara.iglesias@cn-valdecierzo.es"


@pytest.fixture
def personas(central, crear_usuario):
    central["sara"] = crear_usuario("Sara Iglesias Prieto", SARA, "supervisor", "A9")
    return central


def cabecera(entrar, correo):
    token, _ = entrar(correo)
    return {"Authorization": f"Bearer {token}"}


def test_la_supervisora_de_a9_sube_la_barrera_y_queda_en_el_registro(api, entrar, personas, conexion):
    h = cabecera(entrar, SARA)
    r = api.post("/acceso/barrera", json={"accion": "subir"}, headers=h)
    assert r.status_code == 200, r.text
    estado = r.json()
    assert estado["barrera"]["estado"] == "subida" and 0 < estado["barrera"]["segundos_restantes"] <= 20
    assert estado["puede_operar"] is True
    assert estado["movimientos"][0]["accion"] == "barrera_subida"
    assert estado["movimientos"][0]["persona"] == "Sara Iglesias Prieto"
    assert api.post("/acceso/barrera", json={"accion": "bajar"}, headers=h).json()["barrera"]["estado"] == "bajada"
    acciones = [f["accion"] for f in conexion.execute("SELECT accion FROM evento_auditoria ORDER BY id")]
    assert acciones[-2:] == ["barrera_subida", "barrera_bajada"]
    assert auditoria.verificar(conexion)["integro"] is True


def test_la_barrera_baja_sola(api, entrar, personas, conexion):
    h = cabecera(entrar, SARA)
    api.post("/acceso/barrera", json={"accion": "subir"}, headers=h)
    pasado = (datetime.now(timezone.utc) - timedelta(seconds=1)).strftime("%Y-%m-%d %H:%M:%S")
    conexion.execute("UPDATE control_acceso SET barrera_subida_hasta = ?", (pasado,))
    conexion.commit()
    assert api.get("/acceso/estado", headers=h).json()["barrera"]["estado"] == "bajada"


def test_mover_la_camara_guarda_la_posicion_y_la_anota(api, entrar, personas, conexion):
    h = cabecera(entrar, SARA)
    r = api.post("/acceso/camara", json={"giro": 30, "inclinacion": -5, "zoom": 2.5}, headers=h)
    assert r.status_code == 200, r.text
    assert r.json()["camara"] | {} == {"id": "CAM-01", "nombre": "Acceso principal", "giro": 30.0,
                                         "inclinacion": -5.0, "zoom": 2.5}
    detalle = conexion.execute("SELECT detalle FROM evento_auditoria WHERE accion = 'camara_movida'").fetchone()
    assert '"zoom": 2.5' in detalle["detalle"]


@pytest.mark.parametrize("cuerpo", [{"giro": 61, "inclinacion": 0, "zoom": 1},
                                    {"giro": 0, "inclinacion": -21, "zoom": 1},
                                    {"giro": 0, "inclinacion": 0, "zoom": 5}])
def test_la_camara_no_pasa_de_sus_topes(api, entrar, personas, cuerpo):
    assert api.post("/acceso/camara", json=cuerpo, headers=cabecera(entrar, SARA)).status_code == 422


def test_el_auditor_ve_pero_no_opera(api, entrar, personas, conexion):
    h = cabecera(entrar, CORREOS["beatriz"])
    api.post("/acceso/barrera", json={"accion": "subir"}, headers=cabecera(entrar, SARA))
    estado = api.get("/acceso/estado", headers=h)
    assert estado.status_code == 200 and estado.json()["puede_operar"] is False
    assert estado.json()["movimientos"][0]["persona"] == f"Usuario n.º {personas['sara']}"
    assert api.post("/acceso/barrera", json={"accion": "subir"}, headers=h).status_code == 403
    assert api.post("/acceso/camara", json={"giro": 0, "inclinacion": 0, "zoom": 1}, headers=h).status_code == 403


def test_el_administrador_opera(api, entrar, personas, conexion):
    h = cabecera(entrar, CORREOS["alvaro"])
    r = api.post("/acceso/barrera", json={"accion": "subir"}, headers=h)
    assert r.status_code == 200 and r.json()["barrera"]["estado"] == "subida"


@pytest.mark.parametrize("quien", ["laura", "diego"])
def test_otros_supervisores_y_los_tecnicos_no_llegan(api, entrar, personas, conexion, quien):
    h = cabecera(entrar, CORREOS[quien])
    assert api.get("/acceso/estado", headers=h).status_code == 403
    assert api.post("/acceso/barrera", json={"accion": "subir"}, headers=h).status_code == 403
    denegado = conexion.execute("SELECT recurso FROM evento_auditoria WHERE accion = 'acceso_denegado'"
                                " ORDER BY id DESC LIMIT 1").fetchone()
    assert denegado["recurso"].startswith("acceso:")


def test_la_intrusion_de_xt_905_llega_al_estado(api, entrar, personas, conexion):
    conexion.execute("UPDATE lectura SET valor = 4.0 WHERE id = (SELECT l.id FROM lectura l JOIN sensor s"
                     " ON s.id = l.sensor_id WHERE s.tag = 'XT-905' ORDER BY l.instante DESC LIMIT 1)")
    conexion.commit()
    intrusion = api.get("/acceso/estado", headers=cabecera(entrar, SARA)).json()["intrusion"]
    assert intrusion["valor"] == 4.0 and intrusion["nivel"] == "alarma"


def test_el_menu_solo_lo_tienen_quien_debe(personas):
    from cliente.modelo.sesion import Area, Usuario
    def tiene(rol, area=None):
        u = Usuario(1, "X", "x@x.es", rol, Area(area, "") if area else None)
        return "acceso" in [s.clave for s in secciones_de(u)]
    assert tiene("supervisor", "A9") and tiene("auditor") and tiene("administrador")
    assert not tiene("supervisor", "A1") and not tiene("tecnico")


def test_la_imagen_baja_y_sube_la_barrera_y_el_coche_espera(qapp):
    camara = CamaraSimulada()
    camara.resize(800, 450)
    for _ in range(400):
        camara.avanzar(0.05)
        if camara.coche_esperando:
            break
    assert camara.coche_esperando and camara.angulo_barrera == 0
    camara.poner(20, -5, 2.0, True, "alarma")
    for _ in range(60):
        camara.avanzar(0.05)
    assert camara.angulo_barrera == pytest.approx(ANGULO_SUBIDA)
    assert not camara.coche_esperando
    assert camara.zoom == pytest.approx(2.0, abs=0.05)
    camara.grab()          # se dibuja sin errores con la intrusión marcada


def test_la_ventana_de_sara_mueve_la_camara_y_sube_la_barrera(qapp, personas):
    api_cliente = ClienteApi(url="http://testserver", http=TestClient(app))
    datos = api_cliente.login(SARA, CLAVE)
    api_cliente.usar_token(datos["token"])
    sesion = Sesion.desde_respuesta(datos)
    ventana = VentanaBase(sesion, "testserver")
    ventana.show()
    control = ControladorControlAcceso(api_cliente, sesion, ventana, periodo_ms=3_600_000)
    try:
        ventana.mostrar("acceso")
        vista = control.vista
        assert vista.mandos.isVisible() and not vista.solo_lectura.isVisible()
        vista.boton_derecha.click()
        vista.boton_acercar.click()
        assert api_cliente.acceso_estado()["camara"]["giro"] == 10.0
        assert api_cliente.acceso_estado()["camara"]["zoom"] == 1.5
        vista.boton_subir.click()
        assert "subida" in vista.pildora_barrera.text()
        assert vista.tabla.rowCount() == 3
    finally:
        control.detener()
        ventana.close()


def test_la_ventana_del_auditor_es_de_solo_lectura(qapp, personas):
    api_cliente = ClienteApi(url="http://testserver", http=TestClient(app))
    datos = api_cliente.login(CORREOS["beatriz"], CLAVE)
    if datos.get("requiere_2fa"):
        pytest.skip("el auditor de las pruebas entra sin segundo factor")
    api_cliente.usar_token(datos["token"])
    sesion = Sesion.desde_respuesta(datos)
    ventana = VentanaBase(sesion, "testserver")
    ventana.show()
    control = ControladorControlAcceso(api_cliente, sesion, ventana, periodo_ms=3_600_000)
    try:
        ventana.mostrar("acceso")
        assert not control.vista.mandos.isVisible() and control.vista.solo_lectura.isVisible()
    finally:
        control.detener()
        ventana.close()
