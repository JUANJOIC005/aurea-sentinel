"""Diálogo de reautenticación (mockup 13: «Guardar pedirá de nuevo tu código MFA»).

Se usa antes de operaciones sensibles del Administrador: editar umbrales, dar de alta o editar una cuenta.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QVBoxLayout

from .componentes import etiqueta
from .verificacion import CasillasCodigo


class DialogoReautenticacion(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Confirmar con tu código MFA")
        caja = QVBoxLayout(self)
        caja.setContentsMargins(22, 20, 22, 18)
        caja.setSpacing(10)
        caja.addWidget(etiqueta("Confirma con tu código MFA", "H2"))
        aviso = QLabel("El cambio será visible para el Auditor en el registro. Escribe el código de seis dígitos "
                       "de tu aplicación autenticadora.")
        aviso.setWordWrap(True)
        aviso.setObjectName("Suave")
        caja.addWidget(aviso)
        self.casillas = CasillasCodigo()
        caja.addWidget(self.casillas)
        self.error = QLabel()
        self.error.setObjectName("AvisoError")
        self.error.setWordWrap(True)
        self.error.hide()
        caja.addWidget(self.error)
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        self.boton_ok = botones.addButton("Confirmar", QDialogButtonBox.ButtonRole.AcceptRole)
        self.boton_ok.setObjectName("Primario")
        self.boton_ok.setEnabled(False)
        botones.accepted.connect(self.accept)
        botones.rejected.connect(self.reject)
        caja.addWidget(botones)
        self.casillas.cambiado.connect(lambda codigo: self.boton_ok.setEnabled(len(codigo) == 6))
        self.casillas.entrar.connect(lambda: self.boton_ok.click() if self.casillas.completo() else None)

    def codigo(self) -> str:
        return self.casillas.codigo()

    def mostrar_error(self, mensaje: str) -> None:
        self.error.setText(mensaje)
        self.error.show()
        self.casillas.limpiar()

    @staticmethod
    def pedir_codigo(parent=None) -> str | None:
        """Abre el diálogo y devuelve el código escrito, o None si se cancela."""
        dialogo = DialogoReautenticacion(parent)
        if dialogo.exec() == QDialog.DialogCode.Accepted:
            return dialogo.codigo()
        return None
