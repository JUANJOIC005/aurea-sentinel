"""Controlador del Auditor: cumplimiento (10), registro de auditoría (11) e histórico agregado (05)."""
from pathlib import Path

from PySide6.QtCore import QObject, QTimer
from PySide6.QtWidgets import QFileDialog

from ..modelo.api import ClienteApi, ErrorApi, ErrorConexion
from ..modelo.sesion import Sesion
from ..vista.cumplimiento import VistaCumplimiento
from ..vista.historico import VistaHistorico
from ..vista.registro_auditoria import VistaRegistroAuditoria
from ..vista.ventana_base import VentanaBase

PERIODO_REFRESCO_MS = 15_000
SIN_CONEXION = "No se puede conectar con el servidor ({servidor}). Se volverá a intentar solo."


def elegir_archivo_csv(nombre: str) -> str:
    ruta, _ = QFileDialog.getSaveFileName(None, "Exportar", nombre, "CSV (*.csv)")
    return ruta


class ControladorAuditor(QObject):
    def __init__(self, api: ClienteApi, sesion: Sesion, ventana: VentanaBase, elegir_archivo=elegir_archivo_csv,
                 periodo_ms: int = PERIODO_REFRESCO_MS):
        super().__init__()
        self.api, self.sesion, self.ventana = api, sesion, ventana
        self.elegir_archivo = elegir_archivo

        self.cumplimiento = VistaCumplimiento()
        self.sensores = VistaHistorico()
        self.sensores.boton_csv.hide()               # el Auditor no exporta histórico de sensores
        self.registro = VistaRegistroAuditoria("Registro de auditoría",
                                              "Eventos encadenados por hash SHA-256 · identidades seudonimizadas (RGPD)")
        ventana.registrar_vista("cumplimiento", self.cumplimiento)
        ventana.registrar_vista("sensores", self.sensores)
        ventana.registrar_vista("registro", self.registro)
        ventana.mostrar("cumplimiento")

        self.cumplimiento.boton_exportar.clicked.connect(self.exportar_registro)
        self.sensores.consultar.connect(self.consultar_historico)
        self.registro.buscar.connect(self.refrescar_registro)
        self.registro.verificar.connect(self.verificar_registro)
        self.registro.exportar.connect(self.exportar_registro)
        ventana.seccion_elegida.connect(self._al_cambiar_de_seccion)

        self._etiquetas: list[str] = []
        self.refrescar_cumplimiento()
        self._reloj = QTimer(self)
        self._reloj.timeout.connect(self._al_tic)
        self._reloj.start(periodo_ms)

    def detener(self) -> None:
        self._reloj.stop()

    def _fallo(self, vista, error: Exception) -> None:
        vista.mostrar_error(error.mensaje if isinstance(error, ErrorApi) else SIN_CONEXION.format(
            servidor=self.api.servidor))

    def _al_tic(self) -> None:
        if self.cumplimiento.isVisible():
            self.refrescar_cumplimiento()

    def _al_cambiar_de_seccion(self, clave: str) -> None:
        if clave == "cumplimiento":
            self.refrescar_cumplimiento()
        elif clave == "sensores" and not self._etiquetas:
            self._cargar_sensores()
        elif clave == "registro":
            self.refrescar_registro("", None, "")
            self.verificar_registro()

    # ── Cumplimiento (ventana 10) ──
    def refrescar_cumplimiento(self) -> None:
        try:
            resumen = self.api.cumplimiento_resumen()
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.cumplimiento, error)
            return
        self.cumplimiento.mostrar_error(None)
        self.cumplimiento.poner(resumen)

    # ── Histórico agregado (ventana 05) ──
    def _cargar_sensores(self) -> None:
        try:
            sensores = self.api.sensores_inventario()
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.sensores, error)
            return
        self._etiquetas = [s["tag"] for s in sensores]
        self.sensores.poner_sensores(sensores)
        self.sensores.aplicar()                      # se abre ya con datos

    def consultar_historico(self, parametros: dict) -> None:
        vista = self.sensores
        vista.ocupado(True)
        try:
            principal = self.api.historico(parametros["tag"], parametros["horas"] or 24, parametros["desde"],
                                           parametros["hasta"])
            comparado = (self.api.historico(parametros["comparar"], parametros["horas"] or 24, parametros["desde"],
                                            parametros["hasta"]) if parametros["comparar"] else None)
        except ErrorApi as error:
            vista.mostrar_error(error.mensaje)
            return
        except ErrorConexion:
            vista.mostrar_error(SIN_CONEXION.format(servidor=self.api.servidor))
            return
        finally:
            vista.ocupado(False)
        vista.poner_resultado(principal, comparado)

    # ── Registro de auditoría (ventana 11) ──
    def refrescar_registro(self, texto: str, _resultado=None, _texto2: str = "") -> None:
        try:
            eventos = self.api.auditoria_eventos(resultado=self.registro.filtro_actual())
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.registro, error)
            return
        self.registro.mostrar_error(None)
        if texto:
            texto = texto.lower()
            eventos = [e for e in eventos if texto in (e["accion"] or "").lower()
                      or texto in (e["recurso"] or "").lower() or texto in (e["actor"] or "").lower()]
        self.registro.poner_eventos(eventos)

    def verificar_registro(self) -> None:
        try:
            resultado = self.api.auditoria_verificar()
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.registro, error)
            return
        self.registro.poner_integridad(resultado)

    def exportar_registro(self) -> None:
        try:
            contenido = self.api.auditoria_exportar()
        except (ErrorApi, ErrorConexion) as error:
            self._fallo(self.registro, error)
            return
        ruta = self.elegir_archivo("registro_auditoria.csv")
        if not ruta:
            return
        Path(ruta).write_bytes(contenido)
        self.registro.mostrar_error(None)
