"""Comunicación con el servidor. El cliente nunca habla con la base de datos."""
import os

import httpx

URL_POR_DEFECTO = "http://127.0.0.1:8000"


class ErrorApi(Exception):
    """El servidor ha contestado con un error (credenciales malas, datos inválidos…)."""

    def __init__(self, estado: int, mensaje: str):
        super().__init__(mensaje)
        self.estado = estado
        self.mensaje = mensaje


class ErrorConexion(Exception):
    """No se ha podido hablar con el servidor."""


class ClienteApi:
    def __init__(self, url: str | None = None, http: httpx.Client | None = None):
        self.url = (url or os.environ.get("AUREA_API_URL", URL_POR_DEFECTO)).rstrip("/")
        self._http = http or httpx.Client(base_url=self.url, timeout=5.0)
        self._token: str | None = None

    @property
    def servidor(self) -> str:
        """host:puerto, para enseñarlo en la barra de estado."""
        return self.url.split("://", 1)[-1]

    def usar_token(self, token: str | None) -> None:
        self._token = token

    def _llamar(self, metodo: str, ruta: str, crudo: bool = False, **kwargs):
        cabeceras = {"Authorization": f"Bearer {self._token}"} if self._token else {}
        try:
            respuesta = self._http.request(metodo, ruta, headers=cabeceras, **kwargs)
        except httpx.HTTPError as error:
            raise ErrorConexion(str(error)) from error
        if respuesta.status_code >= 400:
            try:
                mensaje = respuesta.json().get("detalle", "Error del servidor.")
            except ValueError:
                mensaje = "Error del servidor."
            raise ErrorApi(respuesta.status_code, mensaje)
        if crudo:
            return respuesta.content
        return respuesta.json() if respuesta.content else None

    # ── Acceso ──
    def login(self, correo: str, password: str) -> dict:
        """Devuelve la sesión, o {"requiere_2fa": True, "desafio": …} si falta el código de 6 dígitos."""
        return self._llamar("POST", "/auth/login", json={"correo": correo, "password": password})

    def configurar_2fa(self, desafio: str) -> dict:
        """Secreto, enlace y QR (SVG) para la aplicación autenticadora. Solo la primera vez."""
        return self._llamar("POST", "/auth/2fa/configurar", json={"desafio": desafio})

    def activar_2fa(self, desafio: str, codigo: str) -> dict:
        return self._llamar("POST", "/auth/2fa/activar", json={"desafio": desafio, "codigo": codigo})

    def verificar_2fa(self, desafio: str, codigo: str) -> dict:
        return self._llamar("POST", "/auth/2fa/verificar", json={"desafio": desafio, "codigo": codigo})

    def registro(self, datos: dict) -> dict:
        return self._llamar("POST", "/auth/registro", json=datos)

    def yo(self) -> dict:
        return self._llamar("GET", "/auth/yo")

    def logout(self) -> None:
        self._llamar("POST", "/auth/logout")

    # ── Datos públicos para el formulario de registro ──
    def areas(self) -> list[dict]:
        return self._llamar("GET", "/publico/areas")

    def supervisores(self, area: str) -> list[dict]:
        return self._llamar("GET", "/publico/supervisores", params={"area": area})

    # ── Datos de la central (el servidor filtra según el rol y el área) ──
    def lecturas_ultimas(self) -> dict:
        return self._llamar("GET", "/lecturas/ultimas")

    def historico(self, tag: str, horas: int = 24, desde: str | None = None, hasta: str | None = None) -> dict:
        return self._llamar("GET", "/lecturas/historico",
                            params=_sin_vacios(tag=tag, horas=horas, desde=desde, hasta=hasta))

    def historico_csv(self, tag: str, horas: int = 24, desde: str | None = None, hasta: str | None = None) -> bytes:
        return self._llamar("GET", "/lecturas/historico/csv", crudo=True,
                            params=_sin_vacios(tag=tag, horas=horas, desde=desde, hasta=hasta))

    def alarmas(self, filtro: str = "activas") -> list[dict]:
        return self._llamar("GET", "/alarmas", params={"filtro": filtro})["alarmas"]

    def equipo(self) -> list[dict]:
        return self._llamar("GET", "/equipo")["tecnicos"]

    def reconocer_alarma(self, alarma_id: int) -> dict:
        return self._llamar("POST", f"/alarmas/{alarma_id}/reconocer")

    # ── Tareas e incidencias (Sprint 3) ──
    def tareas(self, estado: str | None = None) -> list[dict]:
        return self._llamar("GET", "/tareas", params=_sin_vacios(estado=estado))["tareas"]

    def crear_tarea(self, datos: dict) -> dict:
        return self._llamar("POST", "/tareas", json=datos)

    def cambiar_estado_tarea(self, tarea_id: int, estado: str) -> dict:
        return self._llamar("PATCH", f"/tareas/{tarea_id}/estado", json={"estado": estado})

    def incidencias(self, tag: str | None = None) -> list[dict]:
        return self._llamar("GET", "/incidencias", params=_sin_vacios(tag=tag))["incidencias"]

    def crear_incidencia(self, datos: dict) -> dict:
        return self._llamar("POST", "/incidencias", json=datos)

    # ── Registro de auditoría (Sprint 3 · T16; ventana 11, Sprint 4 · T19) ──
    def auditoria_eventos(self, desde: str | None = None, hasta: str | None = None, accion: str | None = None,
                          resultado: str | None = None, limite: int = 200) -> list[dict]:
        return self._llamar("GET", "/auditoria/eventos", params=_sin_vacios(
            desde=desde, hasta=hasta, accion=accion, resultado=resultado, limite=limite))["eventos"]

    def auditoria_verificar(self) -> dict:
        return self._llamar("GET", "/auditoria/verificar")

    def auditoria_exportar(self) -> bytes:
        return self._llamar("GET", "/auditoria/exportar", crudo=True)

    # ── Cumplimiento, Auditor (Sprint 4 · T19, ventana 10) ──
    def cumplimiento_resumen(self) -> dict:
        return self._llamar("GET", "/cumplimiento/resumen")

    # ── Sensores, inventario de solo lectura (Auditor y Administrador) ──
    def sensores_inventario(self) -> list[dict]:
        return self._llamar("GET", "/sensores")["sensores"]

    # ── Control del acceso principal: cámara CAM-01 y barrera ──
    def acceso_estado(self) -> dict:
        return self._llamar("GET", "/acceso/estado")

    def acceso_barrera(self, accion: str) -> dict:
        """accion: «subir» o «bajar»."""
        return self._llamar("POST", "/acceso/barrera", json={"accion": accion})

    def acceso_camara(self, giro: float, inclinacion: float, zoom: float) -> dict:
        return self._llamar("POST", "/acceso/camara", json={"giro": giro, "inclinacion": inclinacion, "zoom": zoom})

    # ── Administrador (Sprint 4 · T19, ventanas 12 y 13) ──
    def admin_cuentas(self, rol: str | None = None, estado: str | None = None, busqueda: str | None = None) -> list[dict]:
        return self._llamar("GET", "/admin/cuentas",
                            params=_sin_vacios(rol=rol, estado=estado, busqueda=busqueda))["cuentas"]

    def admin_solicitudes(self) -> list[dict]:
        return self._llamar("GET", "/admin/solicitudes")["solicitudes"]

    def admin_aprobar(self, usuario_id: int, datos: dict | None = None) -> dict:
        return self._llamar("POST", f"/admin/cuentas/{usuario_id}/aprobar", json=datos or {})

    def admin_rechazar(self, usuario_id: int, motivo: str) -> dict:
        return self._llamar("POST", f"/admin/cuentas/{usuario_id}/rechazar", json={"motivo": motivo})

    def admin_crear_cuenta(self, datos: dict) -> dict:
        return self._llamar("POST", "/admin/cuentas", json=datos)

    def admin_editar_cuenta(self, usuario_id: int, datos: dict) -> dict:
        return self._llamar("PATCH", f"/admin/cuentas/{usuario_id}", json=datos)

    def admin_vinculos(self) -> dict:
        return self._llamar("GET", "/admin/vinculos")["areas"]

    def admin_crear_sensor(self, datos: dict) -> dict:
        return self._llamar("POST", "/admin/sensores", json=datos)

    def admin_sensor_historial(self, tag: str) -> list[dict]:
        return self._llamar("GET", f"/admin/sensores/{tag}/historial")["cambios"]

    def admin_editar_umbrales(self, tag: str, datos: dict) -> dict:
        return self._llamar("PATCH", f"/admin/sensores/{tag}/umbrales", json=datos)

    def salud(self) -> bool:
        try:
            self._llamar("GET", "/salud")
            return True
        except (ErrorApi, ErrorConexion):
            return False


def _sin_vacios(**parametros) -> dict:
    return {k: v for k, v in parametros.items() if v is not None}
