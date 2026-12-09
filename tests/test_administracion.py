"""Pruebas de T19 (servidor): aprobación de cuentas, vínculos, alta/edición y umbrales con reautenticación MFA."""
import pytest

from tests import ayudas


@pytest.fixture
def admin(central, conexion):
    secreto = ayudas.activar_2fa(conexion, central["alvaro"])
    return central["alvaro"], secreto


@pytest.fixture
def auditor(central):
    return central["beatriz"]


def _token(api, entrar, correo):
    token, _ = entrar(correo)
    return {"Authorization": f"Bearer {token}"}


def _cabeceras_admin(api, entrar, admin):
    uid, secreto = admin
    fila = api.get  # solo para claridad; el correo ya está en la cuenta creada
    return _token(api, entrar, "alvaro.campos@cn-valdecierzo.es"), secreto


# ── Permisos: solo el Administrador entra ──
class TestPermisos:
    def test_supervisor_no_ve_cuentas(self, api, entrar, central):
        cab = _token(api, entrar, "laura.mendez@cn-valdecierzo.es")
        assert api.get("/admin/cuentas", headers=cab).status_code == 403

    def test_auditor_no_aprueba_cuentas(self, api, entrar, auditor):
        cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
        assert api.post("/admin/cuentas/1/aprobar", json={}, headers=cab).status_code == 403

    def test_sin_sesion_rechaza(self, api):
        assert api.get("/admin/cuentas").status_code == 401


# ── Listado y solicitudes ──
class TestCuentas:
    def test_lista_todas_las_cuentas(self, api, entrar, admin, central):
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.get("/admin/cuentas", headers=cab)
        assert r.status_code == 200
        correos = {c["correo"] for c in r.json()["cuentas"]}
        assert "laura.mendez@cn-valdecierzo.es" in correos

    def test_filtra_por_rol(self, api, entrar, admin, central):
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.get("/admin/cuentas", params={"rol": "tecnico"}, headers=cab)
        assert all(c["rol"] == "tecnico" for c in r.json()["cuentas"])
        assert len(r.json()["cuentas"]) == 3

    def test_busqueda_por_nombre(self, api, entrar, admin, central):
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.get("/admin/cuentas", params={"busqueda": "Laura"}, headers=cab)
        assert len(r.json()["cuentas"]) == 1

    def test_solicitudes_pendientes(self, api, entrar, admin, crear_usuario):
        crear_usuario("Marcos Gil Arroyo", "marcos.gil@cn-valdecierzo.es", "auditor", None, estado="pendiente")
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.get("/admin/solicitudes", headers=cab)
        assert r.status_code == 200
        assert [c["correo"] for c in r.json()["solicitudes"]] == ["marcos.gil@cn-valdecierzo.es"]


# ── Aprobar / rechazar ──
class TestAprobacion:
    def test_aprobar_activa_la_cuenta(self, api, entrar, admin, crear_usuario):
        nuevo = crear_usuario("Marcos Gil Arroyo", "marcos.gil@cn-valdecierzo.es", "auditor", None,
                              estado="pendiente")
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.post(f"/admin/cuentas/{nuevo}/aprobar", json={}, headers=cab)
        assert r.status_code == 200
        fila = api.get("/admin/cuentas", params={"busqueda": "Marcos"}, headers=cab).json()["cuentas"][0]
        assert fila["estado"] == "activo"

    def test_aprobar_puede_cambiar_el_rol_solicitado(self, api, entrar, admin, crear_usuario):
        nuevo = crear_usuario("Ana Prieto Luque", "ana.prieto@cn-valdecierzo.es", "auditor", None,
                              estado="pendiente")
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.post(f"/admin/cuentas/{nuevo}/aprobar", json={"rol": "administrador"}, headers=cab)
        assert r.status_code == 200
        fila = api.get("/admin/cuentas", params={"busqueda": "Ana"}, headers=cab).json()["cuentas"][0]
        assert fila["rol"] == "administrador"

    def test_no_se_aprueba_dos_veces(self, api, entrar, admin, crear_usuario):
        nuevo = crear_usuario("Marcos Gil Arroyo", "marcos.gil@cn-valdecierzo.es", "auditor", None,
                              estado="pendiente")
        cab, _ = _cabeceras_admin(api, entrar, admin)
        api.post(f"/admin/cuentas/{nuevo}/aprobar", json={}, headers=cab)
        r = api.post(f"/admin/cuentas/{nuevo}/aprobar", json={}, headers=cab)
        assert r.status_code == 409

    def test_aprobar_cuenta_inexistente(self, api, entrar, admin):
        cab, _ = _cabeceras_admin(api, entrar, admin)
        assert api.post("/admin/cuentas/9999/aprobar", json={}, headers=cab).status_code == 404

    def test_rechazar_pide_motivo(self, api, entrar, admin, crear_usuario):
        nuevo = crear_usuario("Marcos Gil Arroyo", "marcos.gil@cn-valdecierzo.es", "auditor", None,
                              estado="pendiente")
        cab, _ = _cabeceras_admin(api, entrar, admin)
        assert api.post(f"/admin/cuentas/{nuevo}/rechazar", json={}, headers=cab).status_code == 422

    def test_rechazar_deja_la_cuenta_rechazada(self, api, entrar, admin, crear_usuario):
        nuevo = crear_usuario("Marcos Gil Arroyo", "marcos.gil@cn-valdecierzo.es", "auditor", None,
                              estado="pendiente")
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.post(f"/admin/cuentas/{nuevo}/rechazar", json={"motivo": "No hace falta otro auditor ahora."},
                     headers=cab)
        assert r.status_code == 200
        fila = api.get("/admin/cuentas", params={"estado": "rechazado"}, headers=cab).json()["cuentas"][0]
        assert fila["motivo"] == "No hace falta otro auditor ahora."

    def test_rechazada_no_puede_iniciar_sesion(self, api, entrar, admin, crear_usuario):
        nuevo = crear_usuario("Marcos Gil Arroyo", "marcos.gil@cn-valdecierzo.es", "auditor", None,
                              estado="pendiente")
        cab, _ = _cabeceras_admin(api, entrar, admin)
        api.post(f"/admin/cuentas/{nuevo}/rechazar", json={"motivo": "No procede su solicitud de acceso."},
                 headers=cab)
        r = api.post("/auth/login", json={"correo": "marcos.gil@cn-valdecierzo.es", "password": "cualquiera"})
        assert r.status_code == 401


# ── Alta y edición (con reautenticación) ──
class TestAltaYEdicion:
    def test_crear_cuenta_exige_codigo_mfa_correcto(self, api, entrar, admin):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        cuerpo = {"nombre": "Rocío Fernández", "correo": "rocio.fernandez@cn-valdecierzo.es",
                  "password": "Valdecierzo-2026-ok!", "rol": "auditor", "codigo_mfa": "000000"}
        assert api.post("/admin/cuentas", json=cuerpo, headers=cab).status_code == 401
        cuerpo["codigo_mfa"] = ayudas.codigo_de(secreto)
        r = api.post("/admin/cuentas", json=cuerpo, headers=cab)
        assert r.status_code == 201

    def test_crear_cuenta_activa_desde_el_principio(self, api, entrar, admin):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        cuerpo = {"nombre": "Rocío Fernández", "correo": "rocio.fernandez@cn-valdecierzo.es",
                  "password": "Valdecierzo-2026-ok!", "rol": "auditor", "codigo_mfa": ayudas.codigo_de(secreto)}
        api.post("/admin/cuentas", json=cuerpo, headers=cab)
        r = api.post("/auth/login", json={"correo": "rocio.fernandez@cn-valdecierzo.es",
                                          "password": "Valdecierzo-2026-ok!"})
        assert r.status_code == 200

    def test_crear_tecnico_sin_supervisor_falla(self, api, entrar, admin):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        cuerpo = {"nombre": "Rocío Fernández", "correo": "rocio.fernandez@cn-valdecierzo.es",
                  "password": "Valdecierzo-2026-ok!", "rol": "tecnico", "codigo_mfa": ayudas.codigo_de(secreto)}
        assert api.post("/admin/cuentas", json=cuerpo, headers=cab).status_code == 422

    def test_crear_correo_duplicado(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        cuerpo = {"nombre": "Otra Laura", "correo": "laura.mendez@cn-valdecierzo.es",
                  "password": "Valdecierzo-2026-ok!", "rol": "auditor", "codigo_mfa": ayudas.codigo_de(secreto)}
        assert api.post("/admin/cuentas", json=cuerpo, headers=cab).status_code == 409

    def test_editar_cuenta_exige_mfa(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.patch(f"/admin/cuentas/{central['diego']}", json={"estado": "bloqueado", "codigo_mfa": "000000"},
                     headers=cab)
        assert r.status_code == 401

    def test_editar_bloquea_la_cuenta(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.patch(f"/admin/cuentas/{central['diego']}",
                     json={"estado": "bloqueado", "codigo_mfa": ayudas.codigo_de(secreto)}, headers=cab)
        assert r.status_code == 200
        fila = api.get("/admin/cuentas", params={"busqueda": "Diego"}, headers=cab).json()["cuentas"][0]
        assert fila["estado"] == "bloqueado"

    def test_editar_cuenta_inexistente(self, api, entrar, admin):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.patch("/admin/cuentas/9999", json={"codigo_mfa": ayudas.codigo_de(secreto)}, headers=cab)
        assert r.status_code == 404

    def test_mismo_codigo_no_vale_dos_veces(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        codigo = ayudas.codigo_de(secreto)
        api.patch(f"/admin/cuentas/{central['diego']}", json={"estado": "bloqueado", "codigo_mfa": codigo},
                 headers=cab)
        r = api.patch(f"/admin/cuentas/{central['diego']}", json={"estado": "activo", "codigo_mfa": codigo},
                     headers=cab)
        assert r.status_code == 401


# ── Vínculos ──
class TestVinculos:
    def test_vinculos_agrupa_por_area(self, api, entrar, admin, central):
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.get("/admin/vinculos", headers=cab)
        assert r.status_code == 200
        areas = r.json()["areas"]
        tecnicos_a1 = next(e["tecnicos"] for e in areas["A1"] if e["supervisor"] == "Laura Méndez Ortiz")
        assert set(tecnicos_a1) == {"Diego Paredes Luna", "Nuria Vega Santos"}


# ── Sensores y umbrales ──
class TestUmbrales:
    def test_editar_umbrales_exige_mfa(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.patch("/admin/sensores/TE-101/umbrales",
                     json={"aviso_alto": 329.0, "justificacion": "Ajuste tras revisión.", "codigo_mfa": "000000"},
                     headers=cab)
        assert r.status_code == 401

    def test_editar_umbrales_guarda_el_cambio(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.patch("/admin/sensores/TE-101/umbrales",
                     json={"aviso_alto": 329.0, "justificacion": "Ajuste tras revisión de vibraciones.",
                          "codigo_mfa": ayudas.codigo_de(secreto)}, headers=cab)
        assert r.status_code == 200
        assert r.json()["umbrales"]["aviso_alto"] == 329.0

    def test_umbral_fuera_de_orden_falla(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.patch("/admin/sensores/TE-101/umbrales",
                     json={"aviso_alto": 1000.0, "justificacion": "Prueba de un valor fuera de rango físico.",
                          "codigo_mfa": ayudas.codigo_de(secreto)}, headers=cab)
        assert r.status_code == 422

    def test_justificacion_corta_falla(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.patch("/admin/sensores/TE-101/umbrales",
                     json={"aviso_alto": 329.0, "justificacion": "corto", "codigo_mfa": ayudas.codigo_de(secreto)},
                     headers=cab)
        assert r.status_code == 422

    def test_sensor_inexistente(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.patch("/admin/sensores/ZZ-999/umbrales",
                     json={"aviso_alto": 1.0, "justificacion": "No debería encontrarlo nunca.",
                          "codigo_mfa": ayudas.codigo_de(secreto)}, headers=cab)
        assert r.status_code == 404

    def test_historial_registra_antes_y_despues(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        api.patch("/admin/sensores/TE-101/umbrales",
                 json={"aviso_alto": 329.0, "justificacion": "Ajuste tras revisión de vibraciones.",
                      "codigo_mfa": ayudas.codigo_de(secreto)}, headers=cab)
        r = api.get("/admin/sensores/TE-101/historial", headers=cab)
        assert r.status_code == 200
        cambio = r.json()["cambios"][0]
        assert cambio["aviso_alto_despues"] == 329.0
        assert cambio["usuario"] == "Álvaro Campos Ibarra"

    def test_historial_vacio_al_principio(self, api, entrar, admin, central):
        cab, _ = _cabeceras_admin(api, entrar, admin)
        r = api.get("/admin/sensores/TE-101/historial", headers=cab)
        assert r.json()["cambios"] == []


class TestAltaDeSensor:
    def _cuerpo(self, secreto, **cambios):
        base = {"tag": "TE-401", "nombre": "Temperatura de prueba", "magnitud": "Temperatura", "unidad": "°C",
               "area": "A1", "valor_nominal": 300.0, "min_fisico": 0.0, "max_fisico": 400.0,
               "aviso_alto": 320.0, "alarma_alto": 330.0, "justificacion": "Nuevo sensor instalado en A1.",
               "codigo_mfa": ayudas.codigo_de(secreto)}
        return base | cambios

    def test_alta_exige_mfa(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        cuerpo = self._cuerpo(secreto, codigo_mfa="000000")
        assert api.post("/admin/sensores", json=cuerpo, headers=cab).status_code == 401

    def test_alta_crea_el_sensor(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.post("/admin/sensores", json=self._cuerpo(secreto), headers=cab)
        assert r.status_code == 201
        assert r.json()["tag"] == "TE-401"

    def test_alta_aparece_en_el_inventario(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        api.post("/admin/sensores", json=self._cuerpo(secreto), headers=cab)
        r = api.get("/sensores", headers=cab)
        assert "TE-401" in {s["tag"] for s in r.json()["sensores"]}

    def test_alta_duplicado_falla(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        assert api.post("/admin/sensores", json=self._cuerpo(secreto), headers=cab).status_code == 201
        segundo = self._cuerpo(secreto, tag="TE-401")
        segundo["codigo_mfa"] = ayudas.codigo_de(secreto, desplazamiento=1)
        r = api.post("/admin/sensores", json=segundo, headers=cab)
        assert r.status_code == 409

    def test_alta_umbral_fuera_de_orden_falla(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.post("/admin/sensores", json=self._cuerpo(secreto, aviso_alto=500.0), headers=cab)
        assert r.status_code == 422

    def test_alta_valor_nominal_fuera_de_rango_falla(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        r = api.post("/admin/sensores", json=self._cuerpo(secreto, valor_nominal=-50.0), headers=cab)
        assert r.status_code == 422

    def test_auditor_no_da_de_alta_sensores(self, api, entrar, auditor, conexion):
        secreto = ayudas.activar_2fa(conexion, auditor)
        cab = _token(api, entrar, "beatriz.lara@cn-valdecierzo.es")
        r = api.post("/admin/sensores", json=self._cuerpo(secreto), headers=cab)
        assert r.status_code == 403

    def test_alta_queda_en_el_historial_del_sensor(self, api, entrar, admin, central):
        cab, secreto = _cabeceras_admin(api, entrar, admin)
        api.post("/admin/sensores", json=self._cuerpo(secreto), headers=cab)
        cambios = api.get("/admin/sensores/TE-401/historial", headers=cab).json()["cambios"]
        assert len(cambios) == 1
        assert cambios[0]["aviso_alto_despues"] == 320.0
        assert cambios[0]["aviso_alto_antes"] is None
