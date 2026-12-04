"""Controlador del Administrador: usuarios y roles (12), sensores y umbrales (13) y su propia actividad (11)."""
from PySide6.QtCore import QObject, QTimer

from ..modelo.api import ClienteApi, ErrorApi, ErrorConexion
from ..modelo.sesion import Sesion
from ..vista.registro_auditoria import VistaRegistroAuditoria
from ..vista.sensores_admin import VistaSensoresAdmin
from ..vista.usuarios import VistaUsuarios
from ..vista.ventana_base import VentanaBase

PERIODO_REFRESCO_MS = 15_000
SIN_CONEXION = "No se puede conectar con el servidor ({servidor}). Se volverá a intentar solo."


class ControladorAdministrador(QObject):
    def __init__(self, api: ClienteApi, sesion: Sesion, ventana: VentanaBase, periodo_ms: int = PERIODO_REFRESCO_MS):
        super().__init__()
        self.api, self.sesion, self.ventana = api, sesion, ventana

        self.usuarios = VistaUsuarios()
        self.sensores = VistaSensoresAdmin()
        self.registro = VistaRegistroAuditoria("Mi actividad", "Tus propios eventos en el registro de auditoría.")
        ventana.registrar_vista("usuarios", self.usuarios)
        ventana.registrar_vista("sensores", self.sensores)
        ventana.registrar_vista("registro", self.registro)
        ventana.mostrar("usuarios")

        self.usuarios.aprobar.connect(self.aprobar_cuenta)
        self.usuarios.rechazar.connect(self.rechazar_cuenta)
        self.usuarios.crear_cuenta.connect(self.crear_cuenta)
        self.usuarios.editar_cuenta.connect(self.editar_cuenta)
        self.usuarios.buscar.connect(self.refrescar_cuentas)
        self.sensores.elegido.connect(self.elegir_sensor)
        self.sensores.guardar.connect(self.guardar_umbrales)
        self.sensores.crear.connect(self.crear_sensor)
        self.registro.buscar.connect(lambda _t: self.refrescar_registro())
        self.registro.verificar.connect(self.refrescar_registro)
        self.registro.exportar.connect(self.exportar_registro)
        ventana.seccion_elegida.connect(self._al_cambiar_de_seccion)

        self._sensor_actual: str | None = None
        self.refrescar_usuarios()
        self._reloj = QTimer(self)
        self._reloj.timeout.connect(self._al_tic)
        self._reloj.start(periodo_ms)

    def detener(self) -> None:
        self._reloj.stop()

    def _fallo(self, vista, error: Exception) -> None:
        vista.mostrar_error(error.mensaje if isinstance(error, ErrorApi) else SIN_CONEXION.format(
            servidor=self.api.servidor))

    def _al_tic(self) -> None:
        if self.usuarios.isVisible():
            self.refrescar_usuarios()

    def _al_cambiar_de_seccion(self, clave: str) -> None:
        if clave == "usuarios":
            self.refrescar_usuarios()
        elif clave == "sensores":
            self.refrescar_sensores()
        elif clave == "registro":
            self.refrescar_registro()

    # ── Usuarios y roles (ventana 12) ──
    def refrescar_usuarios(self, rol: str = "", _estado: str = "", busqueda: str = "") -> None:
        try:
            solicitudes = self.api.admin_solicitudes()
            cuentas = self.api.admin_cuentas(rol=rol or None, busqueda=busqueda or None)
            vinculos = self.api.admin_vinculos()
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.usuarios, error)
            return
        self.usuarios.mostrar_error(None)
        self.usuarios.poner_solicitudes(solicitudes)
        self.usuarios.poner_cuentas(cuentas)
        self.usuarios.poner_vinculos(vinculos)
        self.usuarios.poner_supervisores([c for c in self.api.admin_cuentas(rol="supervisor")])

    def refrescar_cuentas(self, rol: str, estado: str, busqueda: str) -> None:
        self.refrescar_usuarios(rol, estado, busqueda)

    def aprobar_cuenta(self, usuario_id: int) -> None:
        try:
            self.api.admin_aprobar(usuario_id)
        except (ErrorApi, ErrorConexion) as error:
            self.usuarios.mostrar_mensaje(False, error.mensaje if isinstance(error, ErrorApi)
                                        else SIN_CONEXION.format(servidor=self.api.servidor))
            return
        self.usuarios.mostrar_mensaje(True, "Cuenta aprobada.")
        self.refrescar_usuarios()

    def rechazar_cuenta(self, usuario_id: int, motivo: str) -> None:
        try:
            self.api.admin_rechazar(usuario_id, motivo)
        except (ErrorApi, ErrorConexion) as error:
            self.usuarios.mostrar_mensaje(False, error.mensaje if isinstance(error, ErrorApi)
                                        else SIN_CONEXION.format(servidor=self.api.servidor))
            return
        self.usuarios.mostrar_mensaje(True, "Solicitud rechazada.")
        self.refrescar_usuarios()

    def crear_cuenta(self, datos: dict, codigo: str) -> None:
        try:
            self.api.admin_crear_cuenta(datos | {"codigo_mfa": codigo})
        except (ErrorApi, ErrorConexion) as error:
            self.usuarios.mostrar_mensaje(False, error.mensaje if isinstance(error, ErrorApi)
                                        else SIN_CONEXION.format(servidor=self.api.servidor))
            return
        self.usuarios.mostrar_mensaje(True, "Cuenta creada.")
        self.refrescar_usuarios()

    def editar_cuenta(self, usuario_id: int, datos: dict, codigo: str) -> None:
        try:
            self.api.admin_editar_cuenta(usuario_id, datos | {"codigo_mfa": codigo})
        except (ErrorApi, ErrorConexion) as error:
            self.usuarios.mostrar_mensaje(False, error.mensaje if isinstance(error, ErrorApi)
                                        else SIN_CONEXION.format(servidor=self.api.servidor))
            return
        self.usuarios.mostrar_mensaje(True, "Cuenta actualizada.")
        self.refrescar_usuarios()

    # ── Sensores y umbrales (ventana 13) ──
    def refrescar_sensores(self) -> None:
        try:
            sensores = self.api.sensores_inventario()
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.sensores, error)
            return
        self.sensores.mostrar_error(None)
        self.sensores.poner_inventario(sensores)
        if self._sensor_actual:
            self.elegir_sensor(self._sensor_actual)

    def elegir_sensor(self, tag: str) -> None:
        self._sensor_actual = tag
        sensores = {s["tag"]: s for s in self.api.sensores_inventario()}
        if tag not in sensores:
            return
        self.sensores.poner_sensor(sensores[tag])
        try:
            historial = self.api.admin_sensor_historial(tag)
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.sensores, error)
            return
        self.sensores.poner_historial(historial)

    def crear_sensor(self, datos: dict, codigo: str) -> None:
        try:
            self.api.admin_crear_sensor(datos | {"codigo_mfa": codigo})
        except (ErrorApi, ErrorConexion) as error:
            self.sensores.mostrar_error(error.mensaje if isinstance(error, ErrorApi)
                                       else SIN_CONEXION.format(servidor=self.api.servidor))
            return
        self.refrescar_sensores()

    def guardar_umbrales(self, tag: str, cambios: dict, codigo: str) -> None:
        try:
            self.api.admin_editar_umbrales(tag, cambios | {"codigo_mfa": codigo})
        except (ErrorApi, ErrorConexion) as error:
            self.sensores.mostrar_resultado(False, error.mensaje if isinstance(error, ErrorApi)
                                           else SIN_CONEXION.format(servidor=self.api.servidor))
            return
        self.refrescar_sensores()
        self.sensores.mostrar_resultado(True, "Umbrales actualizados. El cambio queda en el registro de auditoría.")

    # ── Mi actividad (ventana 11) ──
    def refrescar_registro(self) -> None:
        try:
            eventos = self.api.auditoria_eventos()
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.registro, error)
            return
        self.registro.mostrar_error(None)
        self.registro.poner_eventos(eventos)
        try:
            self.registro.poner_integridad(self.api.auditoria_verificar())
        except (ErrorApi, ErrorConexion):
            pass

    def exportar_registro(self) -> None:
        try:
            self.api.auditoria_exportar()
        except ErrorApi as error:
            self.registro.mostrar_error(error.mensaje)
        except ErrorConexion:
            self.registro.mostrar_error(SIN_CONEXION.format(servidor=self.api.servidor))
