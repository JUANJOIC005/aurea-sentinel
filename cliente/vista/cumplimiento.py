"""Ventana 10 · Auditor · Panel de cumplimiento (mockup 10): indicadores agregados de los últimos 30 días."""
from PySide6.QtWidgets import (QAbstractItemView, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel,
                               QPushButton, QScrollArea, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from ..modelo import datos
from . import estilos
from .componentes import etiqueta
from .equipo import pildora, tabla, tarjeta_simple
from .tarjetas import Indicador

COLUMNAS_DISPONIBILIDAD = ["ÁREA", "DISPONIBILIDAD (24 H)"]


class VistaCumplimiento(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        raiz = QVBoxLayout(self)
        raiz.setContentsMargins(0, 0, 0, 0)
        desplazable = QScrollArea()
        desplazable.setWidgetResizable(True)
        desplazable.setFrameShape(QFrame.Shape.NoFrame)
        raiz.addWidget(desplazable)
        contenido = QWidget()
        contenido.setObjectName("Fondo")
        desplazable.setWidget(contenido)
        caja = QVBoxLayout(contenido)
        caja.setContentsMargins(0, 0, 8, 8)
        caja.setSpacing(14)

        self.error = QLabel()
        self.error.setObjectName("AvisoError")
        self.error.setWordWrap(True)
        self.error.hide()
        caja.addWidget(self.error)

        rejilla = QGridLayout()
        rejilla.setSpacing(12)
        self.ind_mfa = Indicador("Cobertura MFA", estilos.EN_RANGO)
        self.ind_logins = Indicador("Inicios de sesión fallidos", estilos.AVISO)
        self.ind_lecturas = Indicador("Lecturas rechazadas", estilos.ALARMA)
        self.ind_cambios = Indicador("Cambios de configuración", estilos.ACERO)
        self.ind_integridad = Indicador("Integridad del registro", estilos.AZUL)
        for col, ind in enumerate((self.ind_mfa, self.ind_logins, self.ind_lecturas, self.ind_cambios,
                                   self.ind_integridad)):
            rejilla.addWidget(ind, 0, col)
        caja.addLayout(rejilla)

        marco, cj = tarjeta_simple()
        cj.addWidget(etiqueta("Disponibilidad del dato por área", "H2"))
        cj.addWidget(etiqueta("% de lecturas válidas de los últimos 24 h. Datos agregados: el auditor no ve"
                              " valores de proceso en tiempo real.", "Suave"))
        self.tabla_disponibilidad = tabla(COLUMNAS_DISPONIBILIDAD)
        cj.addWidget(self.tabla_disponibilidad)
        caja.addWidget(marco)

        marco2, cj2 = tarjeta_simple()
        cab = QHBoxLayout()
        cab.addWidget(etiqueta("Controles evaluados (30 días)", "H2"))
        cab.addStretch(1)
        self.boton_exportar = QPushButton("Exportar evidencias (CSV firmado)")
        self.boton_exportar.setObjectName("Secundario")
        cab.addWidget(self.boton_exportar)
        cj2.addLayout(cab)
        self.tabla_eventos = tabla(["DÍA", "LOGIN FALLIDO", "MFA FALLIDO", "LECTURA RECHAZADA", "CAMBIO CONFIG."])
        cj2.addWidget(self.tabla_eventos)
        caja.addWidget(marco2)
        caja.addStretch(1)

    # ── Lo que el controlador ofrece ──
    def mostrar_error(self, mensaje: str | None) -> None:
        self.error.setVisible(bool(mensaje))
        self.error.setText(mensaje or "")

    def poner(self, resumen: dict) -> None:
        cobertura = resumen["cobertura_mfa"]
        self.ind_mfa.poner(f"{datos.numero(cobertura['pct'])} %" if cobertura["pct"] is not None else "—",
                          f"{cobertura['con_mfa']}/{cobertura['cuentas_privilegiadas']} cuentas privilegiadas")
        self.ind_logins.poner(str(resumen["logins_fallidos_30d"]),
                             f"{resumen['bloqueos_temporales_30d']} bloqueos temporales")
        self.ind_lecturas.poner(str(resumen["lecturas_rechazadas_30d"]), "firma inválida o fuera de rango")
        self.ind_cambios.poner(str(resumen["cambios_configuracion_30d"]),
                              f"{resumen['con_reautenticacion_30d']} con reautenticación")
        integro = resumen["integridad_registro"]["integro"]
        self.ind_integridad.poner("✓ Verificada" if integro else "✗ Rota",
                                 f"{resumen['integridad_registro']['eventos']} eventos",
                                 estilos.EN_RANGO if integro else estilos.ALARMA)

        areas = resumen["disponibilidad_por_area"]
        self.tabla_disponibilidad.setRowCount(len(areas))
        for fila, a in enumerate(areas):
            self.tabla_disponibilidad.setItem(fila, 0, QTableWidgetItem(f"{a['area']} · {a['nombre']}"))
            pct = a["pct_validas"]
            color = estilos.EN_RANGO if pct is None or pct >= 99 else estilos.AVISO if pct >= 95 else estilos.ALARMA
            celda = QLabel(f"{datos.numero(pct)} %" if pct is not None else "sin lecturas (24 h)")
            celda.setStyleSheet(f"color: {color}; font-weight: 700; padding-left: 12px;")
            self.tabla_disponibilidad.setCellWidget(fila, 1, celda)
            self.tabla_disponibilidad.setRowHeight(fila, 32)

        serie = resumen["eventos_30d"]
        self.tabla_eventos.setRowCount(len(serie))
        for fila, d in enumerate(serie):
            celdas = [d["dia"], str(d["login_fallido"]), str(d["mfa_fallido"]), str(d["lectura_rechazada"]),
                     str(d["cambio_config"])]
            for col, texto in enumerate(celdas):
                self.tabla_eventos.setItem(fila, col, QTableWidgetItem(texto))
            self.tabla_eventos.setRowHeight(fila, 30)
