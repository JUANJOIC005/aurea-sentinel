"""Qué secciones ve cada rol en el menú lateral y en qué sprint se construye cada ventana."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Seccion:
    clave: str
    texto: str
    icono: str
    grupo: str
    ventana: str     # nº de ventana en los mockups
    sprint: str      # cuándo se construye (tarea del backlog)


MENUS: dict[str, list[Seccion]] = {
    "supervisor": [
        Seccion("panel", "Panel del área", "panel", "OPERACIÓN", "04", "Sprint 2 · T13"),
        Seccion("historico", "Histórico de sensores", "grafica", "OPERACIÓN", "05", "Sprint 2 · T13"),
        Seccion("equipo", "Equipo y tareas", "equipo", "OPERACIÓN", "06", "Sprint 3 · T17"),
        Seccion("alarmas", "Alarmas", "campana", "OPERACIÓN", "04", "Sprint 3 · T17"),
        Seccion("informes", "Informes del área", "informe", "INFORMES", "05", "Sprint 4"),
    ],
    "tecnico": [
        Seccion("turno", "Mi turno", "panel", "MI TRABAJO", "07", "Sprint 3 · T17"),
        Seccion("incidencias", "Mis incidencias", "informe", "MI TRABAJO", "08", "Sprint 3 · T17"),
        Seccion("historico", "Histórico (7 días)", "grafica", "MI TRABAJO", "05", "Sprint 3 · T17"),
    ],
    "auditor": [
        Seccion("cumplimiento", "Cumplimiento", "escudo", "AUDITORÍA", "10", "Sprint 4 · T19"),
        Seccion("registro", "Registro de auditoría", "informe", "AUDITORÍA", "11", "Sprint 4 · T19"),
        Seccion("sensores", "Histórico de sensores", "grafica", "AUDITORÍA", "05", "Sprint 4 · T19"),
    ],
    "administrador": [
        Seccion("usuarios", "Usuarios y roles", "equipo", "ADMINISTRACIÓN", "12", "Sprint 4 · T19"),
        Seccion("sensores", "Sensores y umbrales", "sensor", "ADMINISTRACIÓN", "13", "Sprint 4 · T19"),
        Seccion("registro", "Mi actividad", "informe", "ADMINISTRACIÓN", "11", "Sprint 4 · T19"),
    ],
}

# Control del acceso principal (cámara CAM-01 y barrera). Lo ven el Auditor, el Administrador y, entre los
# supervisores, solo el de A9 (seguridad); el resto de supervisores y los técnicos no lo tienen en el menú.
ACCESO = Seccion("acceso", "Control de acceso", "camara", "SEGURIDAD", "14", "Sprint 4")
AREA_ACCESO = "A9"


def secciones_de(usuario) -> list[Seccion]:
    """Menú de una persona concreta: el de su rol y, si le corresponde, el control de acceso."""
    secciones = list(MENUS[usuario.rol])
    if usuario.rol in ("auditor", "administrador") or (
            usuario.rol == "supervisor" and usuario.area is not None and usuario.area.codigo == AREA_ACCESO):
        secciones.append(ACCESO)
    return secciones
