"""Ventana 13 · Administrador · Sensores y umbrales (mockup 13): inventario, edición de umbrales e historial."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFrame, QHBoxLayout, QLabel,
                               QLineEdit, QPlainTextEdit, QPushButton, QScrollArea, QTableWidgetItem, QVBoxLayout,
                               QWidget)

from ..modelo import datos
from . import estilos
from .componentes import etiqueta
from .equipo import tabla, tarjeta_simple
from .reautenticacion import DialogoReautenticacion

COLUMNAS_SENSORES = ["TAG", "MAGNITUD", "ÁREA", "UNIDAD", "AVISO", "ALARMA", "ESTADO"]
AREAS = [f"A{i}" for i in range(1, 10)]


class DialogoAltaSensor(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Alta de sensor")
        caja = QVBoxLayout(self)
        caja.setSpacing(8)

        def campo(texto: str, widget: QWidget) -> QWidget:
            caja.addWidget(etiqueta(texto, "Etiqueta"))
            caja.addWidget(widget)
            return widget

        self.tag = campo("Tag (ej.: TE-401)", QLineEdit())
        self.nombre = campo("Nombre", QLineEdit())
        self.magnitud = campo("Magnitud", QLineEdit())
        self.unidad = campo("Unidad", QLineEdit())
        self.area = campo("Área", QComboBox())
        for a in AREAS:
            self.area.addItem(a, a)
        fila = QHBoxLayout()
        self.valor_nominal = QDoubleSpinBox()
        self.min_fisico = QDoubleSpinBox()
        self.max_fisico = QDoubleSpinBox()
        for spin in (self.valor_nominal, self.min_fisico, self.max_fisico):
            spin.setRange(-1_000_000, 1_000_000)
            spin.setDecimals(2)
            spin.setMinimumHeight(38)
        columna = QVBoxLayout()
        columna.addWidget(etiqueta("Mínimo físico", "Etiqueta"))
        columna.addWidget(self.min_fisico)
        columna2 = QVBoxLayout()
        columna2.addWidget(etiqueta("Valor nominal", "Etiqueta"))
        columna2.addWidget(self.valor_nominal)
        columna3 = QVBoxLayout()
        columna3.addWidget(etiqueta("Máximo físico", "Etiqueta"))
        columna3.addWidget(self.max_fisico)
        fila.addLayout(columna)
        fila.addLayout(columna2)
        fila.addLayout(columna3)
        caja.addLayout(fila)
        self.justificacion = campo("Motivo del alta", QPlainTextEdit())
        self.justificacion.setFixedHeight(64)

        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        ok = botones.addButton("Dar de alta", QDialogButtonBox.ButtonRole.AcceptRole)
        ok.setObjectName("Primario")
        botones.accepted.connect(self.accept)
        botones.rejected.connect(self.reject)
        caja.addWidget(botones)

    def datos(self) -> dict:
        return {"tag": self.tag.text().strip().upper(), "nombre": self.nombre.text().strip(),
               "magnitud": self.magnitud.text().strip(), "unidad": self.unidad.text().strip(),
               "area": self.area.currentData(), "valor_nominal": self.valor_nominal.value(),
               "min_fisico": self.min_fisico.value(), "max_fisico": self.max_fisico.value(),
               "justificacion": self.justificacion.toPlainText().strip()}


class VistaSensoresAdmin(QWidget):
    elegido = Signal(str)                 # tag
    guardar = Signal(str, dict, str)      # tag, cambios, código MFA
    crear = Signal(dict, str)             # datos, código MFA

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
        fila = QHBoxLayout(contenido)
        fila.setContentsMargins(0, 0, 8, 8)
        fila.setSpacing(14)

        izquierda = QVBoxLayout()
        self.error = QLabel()
        self.error.setObjectName("AvisoError")
        self.error.setWordWrap(True)
        self.error.hide()
        izquierda.addWidget(self.error)
        marco, cj = tarjeta_simple()
        cab = QHBoxLayout()
        cab.addWidget(etiqueta("Inventario de sensores", "H2"))
        cab.addStretch(1)
        self.boton_alta = QPushButton("+ Alta de sensor")
        self.boton_alta.setObjectName("Primario")
        self.boton_alta.clicked.connect(self._alta_sensor)
        cab.addWidget(self.boton_alta)
        cj.addLayout(cab)
        cj.addWidget(etiqueta("Inventario completo de los 36 sensores de las 9 áreas.", "Suave"))
        self.tabla = tabla(COLUMNAS_SENSORES)
        self.tabla.cellClicked.connect(lambda fila_, _col: self.elegido.emit(self._tags[fila_]))
        cj.addWidget(self.tabla)
        izquierda.addWidget(marco)
        fila.addLayout(izquierda, 2)

        self._tags: list[str] = []
        self._sensor_actual: dict | None = None
        fila.addWidget(self._panel_edicion(), 1)

    def _panel_edicion(self) -> QFrame:
        marco, caja = tarjeta_simple()
        marco.setMinimumWidth(320)
        marco.setMaximumWidth(380)
        self.titulo_sensor = etiqueta("Elige un sensor", "H2")
        caja.addWidget(self.titulo_sensor)
        self.subtitulo_sensor = etiqueta("", "Suave")
        self.subtitulo_sensor.setWordWrap(True)
        caja.addWidget(self.subtitulo_sensor)

        def campo(texto: str, widget: QWidget) -> QWidget:
            caja.addWidget(etiqueta(texto, "Etiqueta"))
            caja.addWidget(widget)
            return widget

        fila_umbrales = QHBoxLayout()
        self.alarma_bajo = QDoubleSpinBox()
        self.aviso_bajo = QDoubleSpinBox()
        self.aviso_alto = QDoubleSpinBox()
        self.alarma_alto = QDoubleSpinBox()
        for spin in (self.alarma_bajo, self.aviso_bajo, self.aviso_alto, self.alarma_alto):
            spin.setRange(-1_000_000, 1_000_000)
            spin.setDecimals(2)
            spin.setMinimumHeight(38)
        columna_izq, columna_der = QVBoxLayout(), QVBoxLayout()
        columna_izq.addWidget(etiqueta("Mínimo (alarma)", "Etiqueta"))
        columna_izq.addWidget(self.alarma_bajo)
        columna_izq.addWidget(etiqueta("Aviso bajo", "Etiqueta"))
        columna_izq.addWidget(self.aviso_bajo)
        columna_der.addWidget(etiqueta("Aviso alto", "Etiqueta"))
        columna_der.addWidget(self.aviso_alto)
        columna_der.addWidget(etiqueta("Máximo (alarma)", "Etiqueta"))
        columna_der.addWidget(self.alarma_alto)
        fila_umbrales.addLayout(columna_izq)
        fila_umbrales.addLayout(columna_der)
        caja.addLayout(fila_umbrales)

        self.justificacion = campo("Justificación del cambio", QPlainTextEdit())
        self.justificacion.setPlaceholderText("Motivo del cambio (al menos 10 caracteres). Referencia de informe"
                                              " si procede.")
        self.justificacion.setFixedHeight(72)

        self.aviso_mfa = QLabel("Guardar pedirá de nuevo tu código MFA. El cambio será visible para el Auditor"
                               " en el registro.")
        self.aviso_mfa.setObjectName("AvisoInfo")
        self.aviso_mfa.setWordWrap(True)
        caja.addWidget(self.aviso_mfa)

        self.boton_guardar = QPushButton("Guardar cambios")
        self.boton_guardar.setObjectName("Primario")
        self.boton_guardar.clicked.connect(self._guardar)
        self.boton_guardar.setEnabled(False)
        caja.addWidget(self.boton_guardar)
        self.mensaje = QLabel()
        self.mensaje.setWordWrap(True)
        self.mensaje.hide()
        caja.addWidget(self.mensaje)

        caja.addWidget(etiqueta("Historial de umbrales", "Etiqueta"))
        self.historial = QVBoxLayout()
        caja.addLayout(self.historial)
        self.sin_historial = etiqueta("Sin cambios registrados todavía.", "Suave")
        caja.addWidget(self.sin_historial)
        caja.addStretch(1)
        return marco

    # ── Lo que el controlador ofrece ──
    def mostrar_error(self, mensaje: str | None) -> None:
        self.error.setVisible(bool(mensaje))
        self.error.setText(mensaje or "")

    def poner_inventario(self, sensores: list[dict]) -> None:
        self._tags = [s["tag"] for s in sensores]
        self.tabla.setRowCount(len(sensores))
        for fila, s in enumerate(sensores):
            u = s["umbrales"]
            celdas = [s["tag"], s["magnitud"], s["area"]["codigo"], s["unidad"],
                     f"{datos.numero(u['aviso_bajo'])} / {datos.numero(u['aviso_alto'])}",
                     f"{datos.numero(u['alarma_bajo'])} / {datos.numero(u['alarma_alto'])}",
                     "Activo" if s.get("activo", True) else "Inactivo"]
            for col, texto in enumerate(celdas):
                self.tabla.setItem(fila, col, QTableWidgetItem(texto))
            self.tabla.setRowHeight(fila, 32)

    def poner_sensor(self, sensor: dict) -> None:
        self._sensor_actual = sensor
        u = sensor["umbrales"]
        self.titulo_sensor.setText(f"Editar umbrales · {sensor['tag']}")
        self.subtitulo_sensor.setText(f"{sensor['nombre']} · {sensor['area']['codigo']} {sensor['area']['nombre']}"
                                     f" · rango físico {datos.numero(sensor['min_fisico'])}–"
                                     f"{datos.numero(sensor['max_fisico'])} {sensor['unidad']}")
        for spin, valor in ((self.alarma_bajo, u["alarma_bajo"]), (self.aviso_bajo, u["aviso_bajo"]),
                           (self.aviso_alto, u["aviso_alto"]), (self.alarma_alto, u["alarma_alto"])):
            spin.setValue(valor if valor is not None else 0.0)
        self.justificacion.setPlainText("")
        self.boton_guardar.setEnabled(True)
        self.mensaje.hide()

    def poner_historial(self, cambios: list[dict]) -> None:
        while self.historial.count():
            viejo = self.historial.takeAt(0).widget()
            if viejo:
                viejo.setParent(None)
                viejo.deleteLater()
        for cambio in cambios[:5]:
            texto = (f"<b>{datos.fecha_hora(cambio['instante'])}</b> · {cambio['usuario']}<br>"
                    f"<span style='color:{estilos.TEXTO_SUAVE}'>{cambio['justificacion']}</span>")
            etq = QLabel(texto)
            etq.setWordWrap(True)
            etq.setStyleSheet("font-size: 12px;")
            self.historial.addWidget(etq)
        self.sin_historial.setVisible(not cambios)

    def mostrar_resultado(self, correcto: bool, texto: str) -> None:
        self.mensaje.setObjectName("AvisoOk" if correcto else "AvisoError")
        self.mensaje.style().unpolish(self.mensaje)
        self.mensaje.style().polish(self.mensaje)
        self.mensaje.setText(texto)
        self.mensaje.show()

    # ── Internos ──
    def _alta_sensor(self) -> None:
        dialogo = DialogoAltaSensor(self)
        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return
        datos_ = dialogo.datos()
        if len(datos_["justificacion"]) < 10:
            self.mostrar_error("Escribe un motivo de al menos 10 caracteres para el alta.")
            return
        codigo = DialogoReautenticacion.pedir_codigo(self)
        if codigo:
            self.crear.emit(datos_, codigo)

    def _guardar(self) -> None:
        if self._sensor_actual is None:
            return
        justificacion = self.justificacion.toPlainText().strip()
        if len(justificacion) < 10:
            self.mostrar_resultado(False, "Escribe una justificación de al menos 10 caracteres.")
            return
        cambios = {"alarma_bajo": self.alarma_bajo.value() or None, "aviso_bajo": self.aviso_bajo.value() or None,
                  "aviso_alto": self.aviso_alto.value() or None, "alarma_alto": self.alarma_alto.value() or None,
                  "justificacion": justificacion}
        codigo = DialogoReautenticacion.pedir_codigo(self)
        if codigo:
            self.guardar.emit(self._sensor_actual["tag"], cambios, codigo)
