"""Sensores de entorno y seguridad: humedad exterior, calidad del aire, detección de llama y cámara de acceso."""
from datetime import datetime, timedelta, timezone

from servidor import datos_demo, historico, ingesta, migrate

FIN = datetime(2026, 11, 10, 12, 0, tzinfo=timezone.utc)
ENTORNO = {"BT-705": ("A7", 15.0, 30.0), "MT-805": ("A8", 92.0, 98.0),
           "AT-806": ("A8", 1000.0, 1500.0), "XT-905": ("A9", 1.0, 3.0)}


def instante(segundos_atras: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(seconds=segundos_atras)).strftime("%Y-%m-%dT%H:%M:%SZ")


def test_estan_en_el_catalogo_con_su_area_y_sus_umbrales(conexion):
    filas = conexion.execute("SELECT s.tag, a.codigo, s.aviso_alto, s.alarma_alto FROM sensor s"
                             " JOIN area a ON a.id = s.area_id WHERE s.tag IN ('BT-705', 'MT-805', 'AT-806', 'XT-905')")
    assert {f["tag"]: (f["codigo"], f["aviso_alto"], f["alarma_alto"]) for f in filas} == ENTORNO


def test_una_llama_o_una_intrusion_abren_alarma(conexion):
    resultado = ingesta.ingestar(conexion, [
        {"tag": "BT-705", "instante": instante(4), "valor": 1.2},
        {"tag": "BT-705", "instante": instante(2), "valor": 42.0},
        {"tag": "XT-905", "instante": instante(2), "valor": 4.0},
    ])
    assert resultado["aceptadas"] == 3 and not resultado["rechazadas"]
    abiertas = {f["tag"]: f["nivel"] for f in conexion.execute(
        "SELECT s.tag, a.nivel FROM alarma a JOIN sensor s ON s.id = a.sensor_id WHERE a.estado = 'abierta'")}
    assert abiertas == {"BT-705": "alarma", "XT-905": "alarma"}


def test_el_historico_los_genera_dentro_de_su_rango(conexion):
    historico.cargar(conexion, dias=2, hasta=FIN)
    for tag in ENTORNO:
        fila = conexion.execute("SELECT count(*) AS n, min(l.valor) AS lo, max(l.valor) AS hi, s.min_fisico, s.max_fisico"
                                " FROM lectura l JOIN sensor s ON s.id = l.sensor_id WHERE s.tag = ?", (tag,)).fetchone()
        assert fila["n"] == 2 * 288 + 1
        assert fila["min_fisico"] <= fila["lo"] and fila["hi"] <= fila["max_fisico"]


def test_una_base_creada_sin_ellos_los_recibe_con_su_historico(conexion):
    conexion.execute("DELETE FROM sensor WHERE tag IN ('BT-705', 'MT-805', 'AT-806', 'XT-905')")
    conexion.execute("DELETE FROM schema_migrations WHERE nombre = '005_sensores_entorno.sql'")
    conexion.commit()
    historico.cargar(conexion, dias=1, hasta=FIN)
    conexion.commit()
    antes = conexion.execute("SELECT count(*) AS n FROM lectura").fetchone()["n"]
    assert conexion.execute("SELECT count(*) AS n FROM sensor").fetchone()["n"] == 36

    assert migrate.preparar() == ["005_sensores_entorno.sql"]
    assert conexion.execute("SELECT count(*) AS n FROM sensor").fetchone()["n"] == 40
    assert len(historico.sensores_sin_lecturas(conexion)) == 4

    resultado = historico.cargar(conexion, dias=1, hasta=FIN, solo_sin_lecturas=True)
    assert resultado["sensores"] == 4
    assert conexion.execute("SELECT count(*) AS n FROM lectura").fetchone()["n"] == antes + 4 * (288 + 1)
    assert historico.sensores_sin_lecturas(conexion) == []


def test_el_tecnico_del_area_recibe_el_detector_de_llama(conexion):
    datos_demo.crear_cuentas(conexion, "Valdecierzo-2026-ok!")
    fila = conexion.execute("SELECT u.nombre FROM asignacion_sensor x JOIN usuario u ON u.id = x.tecnico_id"
                            " JOIN sensor s ON s.id = x.sensor_id WHERE s.tag = 'BT-705'").fetchone()
    assert fila is not None and fila["nombre"] == "Mario Serrano Blanco"
