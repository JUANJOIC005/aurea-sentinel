"""Ventana 11 · Registro de auditoría (mockup 11): Auditor (todo el registro) y Administrador («Mi actividad»,
solo sus propios eventos). El servidor decide el ámbito; esta vista es la misma para los dos roles."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from ..modelo import datos
from . import estilos
from .componentes import etiqueta
from .equipo import pildora, tabla, tarjeta_simple

COLUMNAS = ["EVENTO", "FECHA", "ACTOR", "ROL", "ACCIÓN", "RECURSO", "RESULTADO"]
COLOR_RESULTADO = {"ok": estilos.EN_RANGO, "fallo": estilos.AVISO, "denegado": estilos.ALARMA}
FONDO_RESULTADO = {"ok": "#E8F5EE", "fallo": "#FFF3D6", "denegado": "#FBECEC"}


class VistaRegistroAuditoria(QWidget):
    buscar = Signal(str)             # texto libre
    verificar = Signal()
    exportar = Signal()

    def __init__(self, titulo: str, subtitulo: str, parent=None):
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

        self.banner = QFrame()
        self.banner.setObjectName("AvisoOk")
        bl = QHBoxLayout(self.banner)
        self.texto_banner = QLabel()
        bl.addWidget(self.texto_banner, 1)
        self.boton_verificar = QPushButton("Verificar de nuevo")
        self.boton_verificar.setObjectName("Secundario")
        self.boton_verificar.clicked.connect(self.verificar)
        bl.addWidget(self.boton_verificar)
        caja.addWidget(self.banner)

        marco, cj = tarjeta_simple()
        cab = QHBoxLayout()
        cab.addWidget(etiqueta(titulo, "H2"))
        cab.addStretch(1)
        self.boton_exportar = QPushButton("Exportar CSV firmado")
        self.boton_exportar.setObjectName("Secundario")
        self.boton_exportar.clicked.connect(self.exportar)
        cab.addWidget(self.boton_exportar)
        cj.addLayout(cab)
        cj.addWidget(etiqueta(subtitulo, "Suave"))

        filtros = QHBoxLayout()
        self.campo_busqueda = QLineEdit()
        self.campo_busqueda.setPlaceholderText("Acción, recurso o seudónimo")
        self.campo_busqueda.returnPressed.connect(lambda: self.buscar.emit(self.campo_busqueda.text().strip()))
        self.filtro_resultado = QComboBox()
        self.filtro_resultado.addItem("Todos", None)
        for clave in ("ok", "fallo", "denegado"):
            self.filtro_resultado.addItem(clave.capitalize(), clave)
        self.filtro_resultado.currentIndexChanged.connect(lambda _i: self.buscar.emit(self.campo_busqueda.text()))
        boton_buscar = QPushButton("Buscar")
        boton_buscar.setObjectName("Secundario")
        boton_buscar.clicked.connect(lambda: self.buscar.emit(self.campo_busqueda.text().strip()))
        filtros.addWidget(self.campo_busqueda, 1)
        filtros.addWidget(self.filtro_resultado)
        filtros.addWidget(boton_buscar)
        cj.addLayout(filtros)

        self.tabla = tabla(COLUMNAS)
        cj.addWidget(self.tabla)
        caja.addWidget(marco)
        caja.addStretch(1)

    def solo_consulta(self) -> None:
        """El Administrador ve sus eventos, pero verificar la cadena y exportarla es cosa del Auditor."""
        self.banner.hide()
        self.boton_exportar.hide()

    def filtro_actual(self) -> str | None:
        return self.filtro_resultado.currentData()

    def mostrar_error(self, mensaje: str | None) -> None:
        self.error.setVisible(bool(mensaje))
        self.error.setText(mensaje or "")

    def poner_integridad(self, resultado: dict) -> None:
        integro = resultado["integro"]
        self.banner.setObjectName("AvisoOk" if integro else "AvisoError")
        self.banner.style().unpolish(self.banner)
        self.banner.style().polish(self.banner)
        texto = (f"Cadena íntegra. Verificados {resultado['encadenados']} eventos. "
                f"Huella del último bloque: {resultado['ultima_huella'][:16]}…") if integro else (
                f"La cadena está rota en el evento n.º {resultado['primer_error']['id']}: "
                f"{resultado['primer_error']['motivo']}")
        self.texto_banner.setText(texto)

    def poner_eventos(self, eventos: list[dict]) -> None:
        self.tabla.setRowCount(len(eventos))
        for fila, e in enumerate(eventos):
            self.tabla.setItem(fila, 0, _celda(f"#{e['id']}"))
            self.tabla.setItem(fila, 1, _celda(datos.fecha_hora(e["instante"])))
            self.tabla.setItem(fila, 2, _celda(e["actor"]))
            self.tabla.setItem(fila, 3, _celda(e["rol"] or "—"))
            self.tabla.setItem(fila, 4, _celda(e["accion"]))
            self.tabla.setItem(fila, 5, _celda(e["recurso"] or "—"))
            self.tabla.setCellWidget(fila, 6, pildora(e["resultado"].capitalize(), COLOR_RESULTADO[e["resultado"]],
                                                      FONDO_RESULTADO[e["resultado"]]))
            self.tabla.setRowHeight(fila, 34)


def _celda(texto: str) -> QTableWidgetItem:
    return QTableWidgetItem(texto)
