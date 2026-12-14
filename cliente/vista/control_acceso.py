"""Ventana 14 · Control de acceso: imagen de la cámara CAM-01 del acceso principal, mando de la cámara y barrera.

La imagen es simulada (no hay una cámara física en el proyecto): se dibuja la entrada de la central con la garita, la
barrera y los coches que llegan. Un coche se para delante de la barrera bajada y pasa cuando se sube. La cámara gira,
se inclina y hace zoom de verdad sobre esa escena. Si el sensor XT-905 detecta personas sin identificar, la imagen
lo marca con un recuadro rojo.
"""
import math
import random
from datetime import datetime

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from ..modelo import datos
from . import estilos, iconos
from .componentes import etiqueta
from .equipo import pildora, tabla, tarjeta_simple

GIRO_MAX, INCLINACION_MAX, ZOOM_MIN, ZOOM_MAX = 60.0, 20.0, 1.0, 4.0
PASO_GIRO, PASO_INCLINACION, PASO_ZOOM = 10.0, 5.0, 0.5
ANGULO_SUBIDA = 84.0           # grados de la barrera subida
VELOCIDAD_BARRERA = 70.0       # grados por segundo
FOTOGRAMA_MS = 40

ACCIONES = {"barrera_subida": "Barrera subida", "barrera_bajada": "Barrera bajada", "camara_movida": "Cámara movida"}

# Escena (coordenadas del mundo): la cámara a zoom 1 ve 1000 × 562 alrededor de su centro.
ANCHO_VISTA, ALTO_VISTA = 1000.0, 562.0
HORIZONTE = 400.0
Y_BARRERA = 680.0
PIVOTE = QPointF(1110.0, 640.0)
LARGO_BARRERA = 600.0


def _borde_carretera(y: float) -> tuple[float, float]:
    """Bordes izquierdo y derecho de la carretera a la altura y (perspectiva)."""
    f = (y - 420.0) / 480.0
    return 740.0 - f * 390.0, 860.0 + f * 390.0


class CamaraSimulada(QWidget):
    """La imagen de CAM-01. El controlador le da la posición de la cámara y el estado de la barrera."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(560, 315)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._azar = random.Random(905)
        self.giro = self.inclinacion = 0.0
        self.zoom = 1.0
        self._objetivo = (0.0, 0.0, 1.0)
        self.angulo_barrera = 0.0
        self.barrera_subida = False
        self.intrusion = "normal"
        self.coche: dict | None = None
        self._espera_coche = 2.0
        self._t = 0.0
        self._reloj = QTimer(self)
        self._reloj.timeout.connect(self._avanzar)

    # ── Lo que pone el controlador ──
    def poner(self, giro: float, inclinacion: float, zoom: float, barrera_subida: bool, intrusion: str) -> None:
        self._objetivo = (giro, inclinacion, zoom)
        self.barrera_subida = barrera_subida
        self.intrusion = intrusion

    @property
    def coche_esperando(self) -> bool:
        return self.coche is not None and self.coche.get("parado", False)

    # ── Animación ──
    def showEvent(self, evento):
        self._reloj.start(FOTOGRAMA_MS)
        super().showEvent(evento)

    def hideEvent(self, evento):
        self._reloj.stop()
        super().hideEvent(evento)

    def avanzar(self, dt: float) -> None:
        """Mueve la escena dt segundos (público para las pruebas)."""
        self._t += dt
        g, i, z = self._objetivo
        suave = min(1.0, dt * 6.0)
        self.giro += (g - self.giro) * suave
        self.inclinacion += (i - self.inclinacion) * suave
        self.zoom += (z - self.zoom) * suave
        meta = ANGULO_SUBIDA if self.barrera_subida else 0.0
        paso = VELOCIDAD_BARRERA * dt
        self.angulo_barrera += max(-paso, min(paso, meta - self.angulo_barrera))

        if self.coche is None:
            self._espera_coche -= dt
            if self._espera_coche <= 0:
                self.coche = {"y": 430.0, "color": self._azar.choice(["#C9CED6", "#2F3A4A", "#8C1F28", "#E4E6EA",
                                                                     "#3D5A80"]),
                              "matricula": f"{self._azar.randint(1000, 9999)} "
                                           f"{''.join(self._azar.choice('BCDFGHJKLMNPRSTVWXYZ') for _ in range(3))}",
                              "parado": False}
        else:
            c = self.coche
            velocidad = 40.0 + (c["y"] - 430.0) * 0.55
            siguiente = c["y"] + velocidad * dt
            frente = Y_BARRERA - 12.0
            if c["y"] <= frente < siguiente and self.angulo_barrera < 70.0:
                c["y"], c["parado"] = frente, True
            else:
                c["parado"] = False
                c["y"] = siguiente
            if c["y"] > 1050.0:
                self.coche = None
                self._espera_coche = self._azar.uniform(6.0, 12.0)

    def _avanzar(self) -> None:
        self.avanzar(FOTOGRAMA_MS / 1000.0)
        self.update()

    # ── Dibujo ──
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        ancho, alto = self.width(), self.height()
        vw, vh = ANCHO_VISTA / self.zoom, ALTO_VISTA / self.zoom
        cx = 800.0 + self.giro / GIRO_MAX * 520.0
        cy = 500.0 - self.inclinacion / INCLINACION_MAX * 180.0
        p.save()
        p.scale(ancho / vw, alto / vh)
        p.translate(-(cx - vw / 2), -(cy - vh / 2))
        self._escena(p)
        p.restore()
        self._sobreimpresion(p, ancho, alto)
        p.end()

    def _escena(self, p: QPainter) -> None:
        cielo = QLinearGradient(0, -200, 0, HORIZONTE)
        cielo.setColorAt(0, QColor("#7E93AA"))
        cielo.setColorAt(1, QColor("#C3CCD5"))
        p.fillRect(QRectF(-600, -400, 2800, HORIZONTE + 400), cielo)
        # Montes al fondo
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#8D9AA6"))
        monte = QPainterPath(QPointF(-600, HORIZONTE))
        for x in range(-600, 2300, 100):
            monte.lineTo(x, HORIZONTE - 40 - 30 * math.sin(x / 260.0) - 15 * math.sin(x / 90.0))
        monte.lineTo(2200, HORIZONTE)
        p.drawPath(monte)
        # La central: torre de refrigeración, contención y edificio de turbina
        p.setBrush(QColor("#B7BEC6"))
        torre = QPainterPath(QPointF(1260, HORIZONTE))
        torre.cubicTo(1290, 330, 1290, 290, 1275, 210)
        torre.lineTo(1395, 210)
        torre.cubicTo(1380, 290, 1380, 330, 1410, HORIZONTE)
        torre.closeSubpath()
        p.drawPath(torre)
        p.setBrush(QColor("#D8DCE1"))
        for k in range(3):
            p.drawEllipse(QPointF(1335 + k * 12, 190 - k * 22), 40 + k * 10, 18 + k * 5)
        p.setBrush(QColor("#A9B1BA"))
        p.drawRect(QRectF(940, 300, 150, HORIZONTE - 300))
        p.drawChord(QRectF(940, 240, 150, 120), 0, 180 * 16)
        p.setBrush(QColor("#9AA3AD"))
        p.drawRect(QRectF(1090, 330, 150, HORIZONTE - 330))
        p.drawRect(QRectF(380, 345, 260, HORIZONTE - 345))
        # Terreno
        suelo = QLinearGradient(0, HORIZONTE, 0, 1100)
        suelo.setColorAt(0, QColor("#7F8C74"))
        suelo.setColorAt(1, QColor("#5E6B56"))
        p.fillRect(QRectF(-600, HORIZONTE, 2800, 800), suelo)
        # Valla perimetral
        p.setPen(QPen(QColor("#4A5560"), 2))
        p.drawLine(QPointF(-600, 455), QPointF(700, 455))
        p.drawLine(QPointF(1300, 455), QPointF(2200, 455))
        p.drawLine(QPointF(-600, 432), QPointF(700, 432))
        p.drawLine(QPointF(1300, 432), QPointF(2200, 432))
        for x in list(range(-600, 700, 40)) + list(range(1300, 2200, 40)):
            p.drawLine(QPointF(x, 425), QPointF(x, 460))
        # Carretera con línea central
        izq0, der0 = _borde_carretera(420)
        izq1, der1 = _borde_carretera(1100)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#4B4F55"))
        p.drawPolygon(QPolygonF([QPointF(izq0, 420), QPointF(der0, 420), QPointF(der1, 1100), QPointF(izq1, 1100)]))
        p.setBrush(QColor("#E9E3C8"))
        for k in range(9):
            y0 = 430 + k * k * 9.0
            y1 = y0 + 10 + k * 5
            if y0 > 1100:
                break
            w0, w1 = 2 + (y0 - 420) / 120, 2 + (y1 - 420) / 120
            p.drawPolygon(QPolygonF([QPointF(800 - w0, y0), QPointF(800 + w0, y0), QPointF(800 + w1, y1),
                                     QPointF(800 - w1, y1)]))
        # Línea de detención
        izq, der = _borde_carretera(Y_BARRERA + 18)
        p.setBrush(QColor("#EDEDED"))
        p.drawRect(QRectF(izq, Y_BARRERA + 14, der - izq, 7))
        # Garita
        p.setBrush(QColor("#D9D4C7"))
        p.drawRect(QRectF(1150, 520, 190, 190))
        p.setBrush(QColor("#7D2E2E"))
        p.drawRect(QRectF(1138, 505, 214, 22))
        p.setBrush(QColor("#5F7C93"))
        p.drawRect(QRectF(1168, 560, 70, 60))
        p.drawRect(QRectF(1255, 560, 70, 60))
        p.setPen(QColor("#1B2A41"))
        fuente = QFont(self.font())
        fuente.setPixelSize(14)
        fuente.setBold(True)
        p.setFont(fuente)
        p.drawText(QRectF(1150, 506, 190, 20), Qt.AlignmentFlag.AlignCenter, "CONTROL DE ACCESO")
        # Coche (por detrás de la barrera si aún no ha llegado)
        if self.coche and self.coche["y"] <= Y_BARRERA:
            self._dibujar_coche(p)
        self._dibujar_barrera(p)
        if self.coche and self.coche["y"] > Y_BARRERA:
            self._dibujar_coche(p)
        if self.intrusion != "normal":
            self._dibujar_intruso(p)

    def _dibujar_barrera(self, p: QPainter) -> None:
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#E0B21A"))
        p.drawRect(QRectF(PIVOTE.x() - 18, PIVOTE.y() - 30, 36, 100))
        p.save()
        p.translate(PIVOTE)
        p.rotate(self.angulo_barrera)
        tramos = 10
        largo = LARGO_BARRERA / tramos
        for k in range(tramos):
            p.setBrush(QColor("#C62828") if k % 2 == 0 else QColor("#F4F4F4"))
            p.drawRect(QRectF(-(k + 1) * largo, -7, largo, 14))
        p.restore()
        p.setBrush(QColor("#2B2B2B"))
        p.drawEllipse(PIVOTE, 9, 9)
        luz = QColor("#2ECC71") if self.barrera_subida and self.angulo_barrera > 70 else QColor("#E53935")
        p.setBrush(luz)
        p.drawEllipse(QPointF(PIVOTE.x(), PIVOTE.y() - 44), 9, 9)

    def _dibujar_coche(self, p: QPainter) -> None:
        c = self.coche
        y = c["y"]
        k = 0.12 + (y - 420.0) / 480.0 * 1.05
        ancho, alto = 250 * k, 150 * k
        x0 = 800 - ancho / 2
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 70))
        p.drawEllipse(QRectF(x0 - 10 * k, y - 8 * k, ancho + 20 * k, 22 * k))
        p.setBrush(QColor(c["color"]))
        p.drawRoundedRect(QRectF(x0, y - alto * 0.62, ancho, alto * 0.62), 14 * k, 14 * k)
        p.drawRoundedRect(QRectF(x0 + ancho * 0.14, y - alto, ancho * 0.72, alto * 0.45), 18 * k, 18 * k)
        p.setBrush(QColor("#28323E"))
        p.drawRoundedRect(QRectF(x0 + ancho * 0.19, y - alto * 0.94, ancho * 0.62, alto * 0.32), 10 * k, 10 * k)
        p.setBrush(QColor("#FFF5CC"))
        p.drawEllipse(QRectF(x0 + ancho * 0.06, y - alto * 0.48, ancho * 0.16, alto * 0.13))
        p.drawEllipse(QRectF(x0 + ancho * 0.78, y - alto * 0.48, ancho * 0.16, alto * 0.13))
        p.setBrush(QColor("#F7F7F7"))
        placa = QRectF(800 - ancho * 0.2, y - alto * 0.27, ancho * 0.4, alto * 0.12)
        p.drawRect(placa)
        if k > 0.45:
            p.setPen(QColor("#111111"))
            fuente = QFont(self.font())
            fuente.setPixelSize(max(6, int(placa.height() * 0.75)))
            fuente.setBold(True)
            p.setFont(fuente)
            p.drawText(placa, Qt.AlignmentFlag.AlignCenter, c["matricula"])

    def _dibujar_intruso(self, p: QPainter) -> None:
        x, y = 520.0 + 30 * math.sin(self._t * 0.6), 540.0
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#22262B"))
        p.drawEllipse(QPointF(x, y - 62), 9, 9)
        p.drawRoundedRect(QRectF(x - 11, y - 52, 22, 36), 6, 6)
        p.drawRect(QRectF(x - 9, y - 18, 7, 22))
        p.drawRect(QRectF(x + 2, y - 18, 7, 22))
        rojo = QColor(estilos.ALARMA)
        p.setPen(QPen(rojo, 3))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(QRectF(x - 26, y - 80, 52, 92))
        fuente = QFont(self.font())
        fuente.setPixelSize(13)
        fuente.setBold(True)
        p.setFont(fuente)
        p.fillRect(QRectF(x - 26, y - 100, 150, 20), rojo)
        p.setPen(QColor("#FFFFFF"))
        p.drawText(QRectF(x - 22, y - 100, 146, 20), Qt.AlignmentFlag.AlignVCenter, "NO IDENTIFICADO")

    def _sobreimpresion(self, p: QPainter, ancho: int, alto: int) -> None:
        # Líneas de barrido y viñeta, para que parezca una imagen de vigilancia
        p.setPen(QPen(QColor(0, 0, 0, 18), 1))
        for y in range(0, alto, 3):
            p.drawLine(0, y, ancho, y)
        fuente = QFont(estilos.FUENTE_MONO.split(",")[0].strip('"'))
        fuente.setPixelSize(max(11, int(alto / 30)))
        fuente.setBold(True)
        p.setFont(fuente)
        alto_texto = fuente.pixelSize() + 8

        def rotulo(texto: str, x: float, y: float, derecha: bool = False, fondo: QColor | None = None) -> None:
            ancho_texto = p.fontMetrics().horizontalAdvance(texto) + 14
            caja = QRectF(x - ancho_texto if derecha else x, y, ancho_texto, alto_texto)
            p.fillRect(caja, fondo or QColor(0, 0, 0, 140))
            p.setPen(QColor("#FFFFFF"))
            p.drawText(caja, Qt.AlignmentFlag.AlignCenter, texto)

        rotulo("CAM-01 · ACCESO PRINCIPAL", 10, 10)
        rotulo(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), ancho - 10, 10, derecha=True)
        rotulo(f"GIRO {self.giro:+.0f}°  INCL {self.inclinacion:+.0f}°  ZOOM {self.zoom:.1f}×".replace(".", ","),
               10, alto - alto_texto - 10)
        estado = "BARRERA SUBIDA" if self.angulo_barrera > 70 else \
            "BARRERA BAJADA" if self.angulo_barrera < 1 and not self.barrera_subida else "BARRERA EN MOVIMIENTO"
        color = QColor(estilos.EN_RANGO) if self.angulo_barrera > 70 else QColor(0, 0, 0, 140)
        rotulo(estado, ancho - 10, alto - alto_texto - 10, derecha=True, fondo=color)
        if self.coche_esperando:
            rotulo("VEHÍCULO ESPERANDO", ancho - 10, alto - 2 * alto_texto - 16, derecha=True,
                   fondo=QColor(estilos.AVISO))
        if int(self._t * 2) % 2 == 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#E53935"))
            p.drawEllipse(QPointF(18, 22 + alto_texto), 6, 6)
            p.setPen(QColor("#FFFFFF"))
            p.drawText(QRectF(30, 14 + alto_texto, 60, 16), Qt.AlignmentFlag.AlignVCenter, "REC")


class VistaControlAcceso(QWidget):
    mover = Signal(float, float, float)      # giro, inclinación, zoom (posición absoluta pedida)
    barrera = Signal(str)                    # «subir» o «bajar»

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Fondo")
        self._posicion = (0.0, 0.0, 1.0)
        raiz = QHBoxLayout(self)
        raiz.setContentsMargins(0, 0, 8, 8)
        raiz.setSpacing(14)

        izquierda = QVBoxLayout()
        izquierda.setSpacing(12)
        self.error = QLabel()
        self.error.setObjectName("AvisoError")
        self.error.setWordWrap(True)
        self.error.hide()
        izquierda.addWidget(self.error)

        marco, cj = tarjeta_simple()
        cab = QHBoxLayout()
        cab.addWidget(etiqueta("Cámara del acceso principal", "H2"))
        cab.addStretch(1)
        self.pildora_barrera = pildora("Barrera bajada", estilos.TEXTO, "#EEF1F6")
        cab.addWidget(self.pildora_barrera)
        cj.addLayout(cab)
        self.camara = CamaraSimulada()
        cj.addWidget(self.camara, 1)

        self.mandos = QWidget()
        fila = QHBoxLayout(self.mandos)
        fila.setContentsMargins(0, 4, 0, 0)
        fila.setSpacing(14)
        cruz = QGridLayout()
        cruz.setSpacing(4)
        self.boton_arriba = self._boton("", "Inclinar la cámara hacia arriba", "arriba")
        self.boton_abajo = self._boton("", "Inclinar la cámara hacia abajo", "abajo")
        self.boton_izquierda = self._boton("", "Girar la cámara a la izquierda", "izquierda")
        self.boton_derecha = self._boton("", "Girar la cámara a la derecha", "derecha")
        self.boton_centrar = self._boton("●", "Volver a la posición inicial")
        cruz.addWidget(self.boton_arriba, 0, 1)
        cruz.addWidget(self.boton_izquierda, 1, 0)
        cruz.addWidget(self.boton_centrar, 1, 1)
        cruz.addWidget(self.boton_derecha, 1, 2)
        cruz.addWidget(self.boton_abajo, 2, 1)
        fila.addLayout(cruz)
        zoom = QVBoxLayout()
        zoom.setSpacing(4)
        self.boton_acercar = self._boton("+", "Acercar (zoom)")
        self.boton_alejar = self._boton("−", "Alejar (zoom)")
        zoom.addWidget(self.boton_acercar)
        zoom.addWidget(self.boton_alejar)
        zoom.addStretch(1)
        fila.addLayout(zoom)
        fila.addStretch(1)
        barrera = QVBoxLayout()
        barrera.setSpacing(8)
        self.boton_subir = QPushButton("Subir barrera")
        self.boton_subir.setObjectName("Primario")
        self.boton_bajar = QPushButton("Bajar barrera")
        self.boton_bajar.setObjectName("Secundario")
        for b in (self.boton_subir, self.boton_bajar):
            b.setMinimumWidth(170)
            barrera.addWidget(b)
        barrera.addWidget(etiqueta("La barrera baja sola a los 20 s.", "Suave"))
        fila.addLayout(barrera)
        cj.addWidget(self.mandos)
        self.solo_lectura = etiqueta("Solo lectura: ves la imagen y los movimientos, pero no mueves la cámara ni la"
                                     " barrera.", "Suave")
        self.solo_lectura.setWordWrap(True)
        self.solo_lectura.hide()
        cj.addWidget(self.solo_lectura)
        izquierda.addWidget(marco, 1)
        raiz.addLayout(izquierda, 3)

        derecha = QVBoxLayout()
        derecha.setSpacing(12)
        marco_estado, ce = tarjeta_simple()
        ce.addWidget(etiqueta("Estado del acceso", "H2"))
        self.texto_barrera = etiqueta("Barrera: —", "Etiqueta")
        self.texto_intrusion = etiqueta("XT-905 · personas no identificadas: —", "Etiqueta")
        self.texto_intrusion.setWordWrap(True)
        ce.addWidget(self.texto_barrera)
        ce.addWidget(self.texto_intrusion)
        derecha.addWidget(marco_estado)
        marco_mov, cm = tarjeta_simple()
        cm.addWidget(etiqueta("Últimos movimientos", "H2"))
        cm.addWidget(etiqueta("Quedan también en el registro de auditoría.", "Suave"))
        self.tabla = tabla(["ACCIÓN", "PERSONA", "HORA"])
        self.tabla.setWordWrap(True)
        cm.addWidget(self.tabla, 1)
        derecha.addWidget(marco_mov, 1)
        contenedor = QWidget()
        contenedor.setLayout(derecha)
        contenedor.setMinimumWidth(380)
        contenedor.setMaximumWidth(420)
        raiz.addWidget(contenedor, 1)

        self.boton_arriba.clicked.connect(lambda: self._pedir(0, PASO_INCLINACION, 0))
        self.boton_abajo.clicked.connect(lambda: self._pedir(0, -PASO_INCLINACION, 0))
        self.boton_izquierda.clicked.connect(lambda: self._pedir(-PASO_GIRO, 0, 0))
        self.boton_derecha.clicked.connect(lambda: self._pedir(PASO_GIRO, 0, 0))
        self.boton_acercar.clicked.connect(lambda: self._pedir(0, 0, PASO_ZOOM))
        self.boton_alejar.clicked.connect(lambda: self._pedir(0, 0, -PASO_ZOOM))
        self.boton_centrar.clicked.connect(lambda: self.mover.emit(0.0, 0.0, 1.0))
        self.boton_subir.clicked.connect(lambda: self.barrera.emit("subir"))
        self.boton_bajar.clicked.connect(lambda: self.barrera.emit("bajar"))

    @staticmethod
    def _boton(texto: str, ayuda: str, icono: str | None = None) -> QPushButton:
        b = QPushButton(texto)
        if icono:
            b.setIcon(iconos.icono(icono, estilos.AZUL, 18))
        b.setObjectName("Secundario")
        b.setFixedSize(44, 36)
        b.setToolTip(ayuda)
        b.setAccessibleName(ayuda)
        return b

    def _pedir(self, d_giro: float, d_inclinacion: float, d_zoom: float) -> None:
        g, i, z = self._posicion
        self.mover.emit(max(-GIRO_MAX, min(GIRO_MAX, g + d_giro)),
                        max(-INCLINACION_MAX, min(INCLINACION_MAX, i + d_inclinacion)),
                        max(ZOOM_MIN, min(ZOOM_MAX, z + d_zoom)))

    # ── Lo que el controlador ofrece ──
    def mostrar_error(self, mensaje: str | None) -> None:
        self.error.setText(mensaje or "")
        self.error.setVisible(bool(mensaje))

    def poner_estado(self, estado: dict) -> None:
        cam, barrera, intrusion = estado["camara"], estado["barrera"], estado.get("intrusion")
        self._posicion = (cam["giro"], cam["inclinacion"], cam["zoom"])
        subida = barrera["estado"] == "subida"
        nivel = intrusion["nivel"] if intrusion else "normal"
        self.camara.poner(cam["giro"], cam["inclinacion"], cam["zoom"], subida, nivel)
        self.mandos.setVisible(estado["puede_operar"])
        self.solo_lectura.setVisible(not estado["puede_operar"])
        if subida:
            self.pildora_barrera.setText(f"Barrera subida · baja en {barrera['segundos_restantes']} s")
            self.pildora_barrera.setStyleSheet(f"background: {estilos.FONDO_ESTADO['normal']}; color: {estilos.EN_RANGO};"
                                               " border-radius: 9px; padding: 2px 9px; font-size: 11px; font-weight: 700;")
        else:
            self.pildora_barrera.setText("Barrera bajada")
            self.pildora_barrera.setStyleSheet(f"background: #EEF1F6; color: {estilos.TEXTO}; border-radius: 9px;"
                                               " padding: 2px 9px; font-size: 11px; font-weight: 700;")
        self.texto_barrera.setText("Barrera: subida" if subida else "Barrera: bajada")
        if intrusion:
            texto = {"normal": "sin incidencias", "aviso": "AVISO", "alarma": "ALARMA"}[nivel]
            self.texto_intrusion.setText(f"XT-905 · personas no identificadas: {datos.numero(intrusion['valor'], 1)}"
                                         f"/min · {texto}")
            self.texto_intrusion.setStyleSheet(f"color: {estilos.COLOR_ESTADO[nivel]};")
        else:
            self.texto_intrusion.setText("XT-905 · personas no identificadas: sin datos")
            self.texto_intrusion.setStyleSheet("")
        movimientos = estado.get("movimientos", [])
        self.tabla.setRowCount(len(movimientos))
        for fila, m in enumerate(movimientos):
            persona = " ".join(m["persona"].split()[:2])
            for col, texto in enumerate((ACCIONES.get(m["accion"], m["accion"]), persona,
                                         datos.fecha_hora(m["instante"])[-5:])):
                self.tabla.setItem(fila, col, QTableWidgetItem(texto))
