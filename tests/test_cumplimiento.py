"""Pruebas de T19 (servidor): panel de cumplimiento del Auditor (mockup 10)."""
import pytest

from tests import ayudas


def _token(api, entrar, correo):
    token, _ = entrar(correo)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auditor(central, conexion):
    ayudas.activar_2fa(conexion, central["beatriz"])
    return central["beatriz"]


def test_solo_el_auditor_entra(api, entrar, central):
    cab = _token(api, entrar, "laura.mendez@cn-valdecierzo.es")
    assert api.get("/cumplimiento/resumen", headers=cab).status_code == 403


def test_forma_de_la_respuesta(api, entrar, auditor, central):
    cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
    r = api.get("/cumplimiento/resumen", headers=cab)
    assert r.status_code == 200
    cuerpo = r.json()
    for clave in ("cobertura_mfa", "logins_fallidos_30d", "lecturas_rechazadas_30d",
                 "cambios_configuracion_30d", "integridad_registro", "eventos_30d", "disponibilidad_por_area"):
        assert clave in cuerpo


def test_cobertura_mfa_cuenta_solo_roles_privilegiados(api, entrar, auditor, central, conexion):
    ayudas.activar_2fa(conexion, central["laura"])
    cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
    cobertura = api.get("/cumplimiento/resumen", headers=cab).json()["cobertura_mfa"]
    # Laura y Javier (supervisores), Beatriz (auditor) y Álvaro (administrador) son privilegiados; los técnicos no.
    # Solo Beatriz (fixture auditor) y Laura (activada aquí) tienen el MFA activo de los cuatro.
    assert cobertura["cuentas_privilegiadas"] == 4
    assert cobertura["con_mfa"] == 2
    assert cobertura["pct"] == round(100 * 2 / 4, 1)


def test_integridad_registro_integra_al_principio(api, entrar, auditor, central):
    cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
    assert api.get("/cumplimiento/resumen", headers=cab).json()["integridad_registro"]["integro"] is True


def test_logins_fallidos_se_cuentan(api, entrar, auditor, central):
    api.post("/auth/login", json={"correo": "laura.mendez@cn-valdecierzo.es", "password": "mala"})
    api.post("/auth/login", json={"correo": "laura.mendez@cn-valdecierzo.es", "password": "mala"})
    cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
    assert api.get("/cumplimiento/resumen", headers=cab).json()["logins_fallidos_30d"] >= 2


def test_cambios_de_configuracion_cuentan_umbrales_editados(api, entrar, auditor, central, conexion):
    secreto = ayudas.activar_2fa(conexion, central["alvaro"])
    cab_admin = _token(api, entrar, "alvaro.campos@cn-valdecierzo.es")
    api.patch("/admin/sensores/TE-101/umbrales",
             json={"aviso_alto": 329.0, "justificacion": "Ajuste tras revisión de vibraciones.",
                  "codigo_mfa": ayudas.codigo_de(secreto)}, headers=cab_admin)
    cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
    assert api.get("/cumplimiento/resumen", headers=cab).json()["cambios_configuracion_30d"] >= 1


def test_disponibilidad_por_area_incluye_las_nueve(api, entrar, auditor, central):
    cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
    areas = api.get("/cumplimiento/resumen", headers=cab).json()["disponibilidad_por_area"]
    assert {a["area"] for a in areas} == {f"A{i}" for i in range(1, 10)}


def test_disponibilidad_100_con_lecturas_nominales(api, entrar, auditor, central):
    cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
    areas = {a["area"]: a["pct_validas"] for a in api.get("/cumplimiento/resumen", headers=cab).json()[
        "disponibilidad_por_area"]}
    assert areas["A1"] == 100.0
