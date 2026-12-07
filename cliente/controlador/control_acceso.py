"""Controlador del control de acceso (ventana 14): cámara CAM-01 y barrera. Lo usan el Supervisor de A9, el
Auditor (solo lectura) y el Administrador."""
from PySide6.QtCore import QObject, QTimer

from ..modelo.api import ClienteApi, ErrorApi, ErrorConexion
from ..modelo.sesion import Sesion
from ..vista.control_acceso import VistaControlAcceso
from ..vista.ventana_base import VentanaBase

PERIODO_REFRESCO_MS = 2_000
SIN_CONEXION = "No se puede conectar con el servidor ({servidor}). Se volverá a intentar solo."


class ControladorControlAcceso(QObject):
    def __init__(self, api: ClienteApi, sesion: Sesion, ventana: VentanaBase, periodo_ms: int = PERIODO_REFRESCO_MS):
        super().__init__()
        self.api, self.sesion, self.ventana = api, sesion, ventana
        self.vista = VistaControlAcceso()
        ventana.registrar_vista("acceso", self.vista)
        self.vista.mover.connect(self.mover_camara)
        self.vista.barrera.connect(self.mover_barrera)
        ventana.seccion_elegida.connect(lambda clave: self.refrescar() if clave == "acceso" else None)
        self._reloj = QTimer(self)
        self._reloj.timeout.connect(lambda: self.refrescar() if self.vista.isVisible() else None)
        self._reloj.start(periodo_ms)

    def detener(self) -> None:
        self._reloj.stop()

    def _fallo(self, error: Exception) -> None:
        self.vista.mostrar_error(error.mensaje if isinstance(error, ErrorApi)
                                 else SIN_CONEXION.format(servidor=self.api.servidor))

    def _poner(self, estado: dict) -> None:
        self.vista.mostrar_error(None)
        self.vista.poner_estado(estado)

    def refrescar(self) -> None:
        try:
            self._poner(self.api.acceso_estado())
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(error)

    def mover_camara(self, giro: float, inclinacion: float, zoom: float) -> None:
        try:
            self._poner(self.api.acceso_camara(giro, inclinacion, zoom))
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(error)

    def mover_barrera(self, accion: str) -> None:
        try:
            self._poner(self.api.acceso_barrera(accion))
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(error)
