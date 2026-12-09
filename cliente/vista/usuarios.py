"""Ventana 12 · Administrador · Usuarios y roles (mockup 12): solicitudes, vínculos y cuentas."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QDialog, QDialogButtonBox, QFrame, QGridLayout, QHBoxLayout,
                               QHeaderView, QLabel, QLineEdit, QPushButton, QScrollArea, QTableWidgetItem, QVBoxLayout, QWidget)

from . import estilos
from .componentes import etiqueta
from .equipo import pildora, tabla, tarjeta_simple
from .reautenticacion import DialogoReautenticacion

ROLES = [("supervisor", "Supervisor"), ("tecnico", "Técnico de campo"), ("auditor", "Auditor AUREA"),
        ("administrador", "Administrador")]
NOMBRE_ROL = {"supervisor": "Supervisor", "tecnico": "Técnico", "auditor": "Auditor", "administrador": "Administrador"}
AREAS = [f"A{i}" for i in range(1, 10)]
COLUMNAS_CUENTAS = ["USUARIO", "ROL", "ÁREA", "DEPENDE DE", "MFA", "ESTADO", ""]
COLOR_ESTADO_CUENTA = {"activo": estilos.EN_RANGO, "pendiente": estilos.AVISO, "bloqueado": estilos.ALARMA,
                      "bloqueado_temporal": estilos.ALARMA, "rechazado": estilos.ALARMA, "sin_uso": estilos.NEUTRO}
FONDO_ESTADO_CUENTA = {"activo": "#E8F5EE", "pendiente": "#FFF3D6", "bloqueado": "#FBECEC",
                      "bloqueado_temporal": "#FBECEC", "rechazado": "#FBECEC", "sin_uso": "#EEF1F6"}
TEXTO_ESTADO_CUENTA = {"activo": "Activo", "pendiente": "Pendiente", "bloqueado": "Bloqueado",
                      "bloqueado_temporal": "Bloqueado temporal", "rechazado": "Rechazado", "sin_uso": "Sin uso"}


class TarjetaSolicitud(QFrame):
    aprobar = Signal(int)
    rechazar = Signal(int)

    def __init__(self, s: dict, parent=None):
        super().__init__(parent)
        self.usuario_id = s["id"]
        self.setObjectName("Tarjeta")
        fila = QHBoxLayout(self)
        fila.setContentsMargins(12, 10, 12, 10)
        datos_fila = QVBoxLayout()
        titulo = QLabel(f"<b>{s['nombre']}</b> · solicita {NOMBRE_ROL[s['rol']]}")
        datos_fila.addWidget(titulo)
        detalle = (f"Área {s['area']}" if s.get("area") else "") + \
                 (f" · supervisor {s['supervisor']}" if s.get("supervisor") else "")
        if detalle:
            datos_fila.addWidget(etiqueta(detalle, "Suave"))
        fila.addLayout(datos_fila, 1)
        boton_aprobar = QPushButton("Aprobar")
        boton_aprobar.setObjectName("Primario")
        boton_aprobar.clicked.connect(lambda: self.aprobar.emit(self.usuario_id))
        boton_rechazar = QPushButton("Rechazar")
        boton_rechazar.setObjectName("Secundario")
        boton_rechazar.clicked.connect(lambda: self.rechazar.emit(self.usuario_id))
        fila.addWidget(boton_aprobar)
        fila.addWidget(boton_rechazar)


class DialogoCuenta(QDialog):
    """Alta o edición de una cuenta. En edición no se piden nombre/correo/contraseña (ya existen) y el resto sale
    con lo que tiene la cuenta, para no cambiarle el rol sin querer."""

    def __init__(self, supervisores: list[dict], editar: bool = False, parent=None, cuenta: dict | None = None):
        super().__init__(parent)
        self.setWindowTitle("Editar cuenta" if editar else "Nueva cuenta")
        self._editar = editar
        caja = QVBoxLayout(self)
        caja.setSpacing(8)

        def campo(texto: str, widget: QWidget) -> QWidget:
            caja.addWidget(etiqueta(texto, "Etiqueta"))
            caja.addWidget(widget)
            return widget

        if not editar:
            self.nombre = campo("Nombre y apellidos", QLineEdit())
            self.correo = campo("Correo corporativo", QLineEdit())
            self.password = campo("Contraseña provisional", QLineEdit())
            self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.rol = campo("Rol", QComboBox())
        for clave, texto in ROLES:
            self.rol.addItem(texto, clave)
        self.area = campo("Área", QComboBox())
        self.area.addItem("—", None)
        for a in AREAS:
            self.area.addItem(a, a)
        self.supervisor = campo("Supervisor responsable", QComboBox())
        self.supervisor.addItem("—", None)
        self._supervisores = supervisores
        for sup in supervisores:
            self.supervisor.addItem(sup["nombre"], sup["id"])
        if editar:
            self.estado = campo("Estado de la cuenta", QComboBox())
            self.estado.addItem("Sin cambios", None)
            self.estado.addItem("Activo", "activo")
            self.estado.addItem("Bloqueado", "bloqueado")
        if cuenta:
            self.setWindowTitle(f"Editar cuenta · {cuenta['nombre']}")
            self.rol.setCurrentIndex(self.rol.findData(cuenta["rol"]))
            self.area.setCurrentIndex(max(0, self.area.findData(cuenta["area"])))
            self.supervisor.setCurrentIndex(max(0, self.supervisor.findText(cuenta["supervisor"] or "—")))
        self.rol.currentIndexChanged.connect(self._actualizar_visibilidad)
        self._actualizar_visibilidad()

        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        ok = botones.addButton("Guardar", QDialogButtonBox.ButtonRole.AcceptRole)
        ok.setObjectName("Primario")
        botones.accepted.connect(self.accept)
        botones.rejected.connect(self.reject)
        caja.addWidget(botones)

    def _actualizar_visibilidad(self) -> None:
        tecnico = self.rol.currentData() == "tecnico"
        self.supervisor.setEnabled(tecnico)
        self.area.setEnabled(self.rol.currentData() == "supervisor")

    def datos(self) -> dict:
        cuerpo = {"rol": self.rol.currentData(), "area": self.area.currentData() if self.area.isEnabled() else None,
                 "supervisor_id": self.supervisor.currentData() if self.supervisor.isEnabled() else None}
        if not self._editar:
            cuerpo |= {"nombre": self.nombre.text().strip(), "correo": self.correo.text().strip(),
                      "password": self.password.text()}
        else:
            cuerpo["estado"] = self.estado.currentData()
        return cuerpo


class VistaUsuarios(QWidget):
    aprobar = Signal(int)
    rechazar = Signal(int, str)
    crear_cuenta = Signal(dict, str)      # datos, código MFA
    editar_cuenta = Signal(int, dict, str)
    buscar = Signal(str, str, str)        # rol, estado, texto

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
        self.mensaje = QLabel()
        self.mensaje.setWordWrap(True)
        self.mensaje.hide()
        caja.addWidget(self.mensaje)

        marco_sol, cj_sol = tarjeta_simple()
        cab = QHBoxLayout()
        cab.addWidget(etiqueta("Solicitudes pendientes", "H2"))
        self.contador_solicitudes = pildora("0", estilos.AVISO, "#FFF3D6")
        cab.addWidget(self.contador_solicitudes)
        cab.addStretch(1)
        cj_sol.addLayout(cab)
        self._solicitudes = QVBoxLayout()
        self._solicitudes.setSpacing(8)
        cj_sol.addLayout(self._solicitudes)
        self.sin_solicitudes = etiqueta("No hay solicitudes pendientes.", "Suave")
        cj_sol.addWidget(self.sin_solicitudes)
        caja.addWidget(marco_sol)

        marco_vinc, cj_vinc = tarjeta_simple()
        cj_vinc.addWidget(etiqueta("Vínculos Supervisor → Técnicos", "H2"))
        self._rejilla_vinculos = QGridLayout()
        self._rejilla_vinculos.setSpacing(10)
        cj_vinc.addLayout(self._rejilla_vinculos)
        caja.addWidget(marco_vinc)

        marco_cu, cj_cu = tarjeta_simple()
        cab2 = QHBoxLayout()
        cab2.addWidget(etiqueta("Cuentas", "H2"))
        self._grupo_filtro = QButtonGroup(self)
        self._grupo_filtro.setExclusive(True)
        self._filtros: dict[str, QPushButton] = {}
        for clave, texto in (("", "Todas"), ("supervisor", "Supervisores"), ("tecnico", "Técnicos"),
                             ("auditor", "Auditores"), ("administrador", "Administradores")):
            boton = QPushButton(texto)
            boton.setObjectName("Secundario")
            boton.setCheckable(True)
            boton.setStyleSheet("QPushButton { min-height: 30px; padding: 0 12px; }"
                                " QPushButton:checked { background: %s; color: white; }" % estilos.AZUL)
            boton.clicked.connect(lambda _=False, c=clave: self._al_filtrar())
            self._grupo_filtro.addButton(boton)
            self._filtros[clave] = boton
            cab2.addWidget(boton)
        self._filtros[""].setChecked(True)
        cab2.addStretch(1)
        self.campo_busqueda = QLineEdit()
        self.campo_busqueda.setPlaceholderText("Buscar por nombre o correo")
        self.campo_busqueda.setFixedWidth(200)
        self.campo_busqueda.returnPressed.connect(self._al_filtrar)
        cab2.addWidget(self.campo_busqueda)
        self.boton_nueva = QPushButton("+ Nueva cuenta")
        self.boton_nueva.setObjectName("Primario")
        self.boton_nueva.clicked.connect(self._nueva_cuenta)
        cab2.addWidget(self.boton_nueva)
        cj_cu.addLayout(cab2)
        self.tabla = tabla(COLUMNAS_CUENTAS)
        self.tabla.setMinimumHeight(300)                  # unas 7 cuentas a la vista también en pantallas pequeñas
        cabecera = self.tabla.horizontalHeader()
        for columna, ancho in ((5, 150), (6, 80)):        # son widgets: no cuentan para el ajuste automático
            cabecera.setSectionResizeMode(columna, QHeaderView.ResizeMode.Fixed)
            self.tabla.setColumnWidth(columna, ancho)
        cj_cu.addWidget(self.tabla)
        caja.addWidget(marco_cu)
        caja.addStretch(1)

        self._cuentas: list[dict] = []
        self._supervisores: list[dict] = []

    # ── Estado ──
    def mostrar_error(self, mensaje: str | None) -> None:
        self.error.setVisible(bool(mensaje))
        self.error.setText(mensaje or "")

    def mostrar_mensaje(self, correcto: bool, texto: str) -> None:
        self.mensaje.setObjectName("AvisoOk" if correcto else "AvisoError")
        self.mensaje.style().unpolish(self.mensaje)
        self.mensaje.style().polish(self.mensaje)
        self.mensaje.setText(texto)
        self.mensaje.show()

    def poner_solicitudes(self, solicitudes: list[dict]) -> None:
        while self._solicitudes.count():
            viejo = self._solicitudes.takeAt(0).widget()
            if viejo:
                viejo.setParent(None)
                viejo.deleteLater()
        for s in solicitudes:
            tarjeta = TarjetaSolicitud(s)
            tarjeta.aprobar.connect(self.aprobar)
            tarjeta.rechazar.connect(lambda uid=s["id"]: self._pedir_rechazo(uid))
            self._solicitudes.addWidget(tarjeta)
        self.contador_solicitudes.setText(str(len(solicitudes)))
        self.sin_solicitudes.setVisible(not solicitudes)

    def poner_vinculos(self, areas: dict) -> None:
        while self._rejilla_vinculos.count():
            viejo = self._rejilla_vinculos.takeAt(0).widget()
            if viejo:
                viejo.setParent(None)
                viejo.deleteLater()
        fila = col = 0
        for area, supervisores in sorted(areas.items()):
            marco = QFrame()
            marco.setObjectName("Tarjeta")
            cj = QVBoxLayout(marco)
            cj.addWidget(etiqueta(area, "Etiqueta"))
            if not supervisores:
                cj.addWidget(etiqueta("Sin supervisor", "Suave"))
            for s in supervisores:
                cj.addWidget(QLabel(f"<b>{s['supervisor']}</b>"))
                cj.addWidget(etiqueta(", ".join(s["tecnicos"]) or "sin técnicos", "Suave"))
            self._rejilla_vinculos.addWidget(marco, fila, col)
            col += 1
            if col == 3:
                col, fila = 0, fila + 1

    def poner_cuentas(self, cuentas: list[dict]) -> None:
        self._cuentas = cuentas
        self.tabla.setRowCount(len(cuentas))
        for fila, c in enumerate(cuentas):
            self.tabla.setItem(fila, 0, QTableWidgetItem(f"{c['nombre']} · {c['correo']}"))
            self.tabla.setItem(fila, 1, QTableWidgetItem(NOMBRE_ROL[c["rol"]]))
            self.tabla.setItem(fila, 2, QTableWidgetItem(c["area"] or "—"))
            self.tabla.setItem(fila, 3, QTableWidgetItem(c["supervisor"] or "—"))
            self.tabla.setItem(fila, 4, QTableWidgetItem("Sí" if c["mfa"] else "No"))
            estado = c["estado"]
            self.tabla.setCellWidget(fila, 5, pildora(f"● {TEXTO_ESTADO_CUENTA[estado]}", COLOR_ESTADO_CUENTA[estado],
                                                      FONDO_ESTADO_CUENTA[estado]))
            boton = QPushButton("Editar")
            boton.setObjectName("Enlace")
            boton.clicked.connect(lambda _=False, i=c["id"]: self._editar_cuenta(i))
            self.tabla.setCellWidget(fila, 6, boton)
            self.tabla.setRowHeight(fila, 38)

    def poner_supervisores(self, supervisores: list[dict]) -> None:
        self._supervisores = supervisores

    def filtro_actual(self) -> tuple[str, str]:
        """Rol y texto elegidos, para que el refresco automático no los deshaga."""
        return next(c for c, b in self._filtros.items() if b.isChecked()), self.campo_busqueda.text().strip()

    # ── Internos ──
    def _al_filtrar(self) -> None:
        rol, texto = self.filtro_actual()
        self.buscar.emit(rol, "", texto)

    def _pedir_rechazo(self, usuario_id: int) -> None:
        from PySide6.QtWidgets import QInputDialog
        motivo, ok = QInputDialog.getText(self, "Rechazar solicitud", "Motivo del rechazo:")
        if ok and motivo.strip():
            self.rechazar.emit(usuario_id, motivo.strip())

    def _nueva_cuenta(self) -> None:
        dialogo = DialogoCuenta(self._supervisores, editar=False, parent=self)
        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return
        datos = dialogo.datos()
        if len(datos.get("password", "")) < 12:
            self.mostrar_mensaje(False, "La contraseña provisional debe tener al menos 12 caracteres.")
            return
        codigo = DialogoReautenticacion.pedir_codigo(self)
        if codigo:
            self.crear_cuenta.emit(datos, codigo)

    def _editar_cuenta(self, usuario_id: int) -> None:
        cuenta = next(c for c in self._cuentas if c["id"] == usuario_id)
        dialogo = DialogoCuenta(self._supervisores, editar=True, parent=self, cuenta=cuenta)
        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return
        codigo = DialogoReautenticacion.pedir_codigo(self)
        if codigo:
            self.editar_cuenta.emit(usuario_id, dialogo.datos(), codigo)
