"""Control del acceso principal: cámara CAM-01 (giro, inclinación y zoom) y barrera de entrada.

La Supervisora de A9 (Red OT y ciberseguridad, que lleva la seguridad física) y el Administrador mueven la cámara
y suben o bajan la barrera; el Auditor solo ve la imagen y los movimientos (con los nombres ocultos, como en el registro). Los demás roles, y los supervisores de
otras áreas, reciben el mismo 403 que en el resto de la aplicación. Cada movimiento de cámara y cada apertura o
cierre de la barrera queda en el registro de auditoría encadenado.

La barrera, una vez subida, baja sola a los `SEGUNDOS_SUBIDA` segundos (como una barrera real cuando pasa el coche).
"""
from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .. import auditoria, db
from .permisos import PERMISOS, Acceso, denegar, requiere

router = APIRouter(prefix="/acceso")

AREA_ACCESO = "A9"
SEGUNDOS_SUBIDA = 20
FORMATO = "%Y-%m-%d %H:%M:%S"
SENSOR_CAMARA = "XT-905"
ACCIONES = ("barrera_subida", "barrera_bajada", "camara_movida")


def _ahora() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _iso(texto: str | None) -> str | None:
    return texto.replace(" ", "T") + "Z" if texto else None


def _comprobar_area(acceso: Acceso, accion: str) -> None:
    """Un Supervisor solo llega aquí si es el del área A9."""
    if acceso.ambito == "area" and (acceso.usuario.get("area") or {}).get("codigo") != AREA_ACCESO:
        denegar(acceso.usuario, "acceso", accion, "area")


def _puede_operar(usuario: dict) -> bool:
    ambito = PERMISOS[("acceso", "operar")].get(usuario["rol"])
    if ambito is None:
        return False
    return ambito != "area" or (usuario.get("area") or {}).get("codigo") == AREA_ACCESO


def _estado(conn, usuario: dict) -> dict:
    fila = conn.execute("SELECT giro, inclinacion, zoom, barrera_subida_hasta FROM control_acceso WHERE id = 1").fetchone()
    ahora = _ahora()
    hasta = fila["barrera_subida_hasta"]
    restantes = 0
    if hasta:
        restantes = int((datetime.strptime(hasta, FORMATO).replace(tzinfo=timezone.utc) - ahora).total_seconds())
    subida = restantes > 0
    lectura = conn.execute(
        "SELECT l.valor, l.instante, s.aviso_alto, s.alarma_alto FROM lectura l JOIN sensor s ON s.id = l.sensor_id"
        " WHERE s.tag = ? ORDER BY l.instante DESC LIMIT 1", (SENSOR_CAMARA,)).fetchone()
    intrusion = None
    if lectura:
        nivel = "alarma" if lectura["alarma_alto"] is not None and lectura["valor"] >= lectura["alarma_alto"] else \
            "aviso" if lectura["aviso_alto"] is not None and lectura["valor"] >= lectura["aviso_alto"] else "normal"
        intrusion = {"valor": lectura["valor"], "instante": _iso(lectura["instante"]), "nivel": nivel}
    ocultar = usuario["rol"] == "auditor"     # como en el registro de auditoría: «Usuario n.º 12»
    movimientos = [
        {"instante": _iso(e["instante"]), "accion": e["accion"],
         "persona": f"Usuario n.º {e['actor_id']}" if ocultar else (e["nombre"] or "—"), "detalle": e["detalle"]}
        for e in conn.execute(
            "SELECT e.instante, e.accion, e.detalle, e.actor_id, u.nombre FROM evento_auditoria e"
            " LEFT JOIN usuario u ON u.id = e.actor_id"
            f" WHERE e.accion IN ({', '.join('?' * len(ACCIONES))}) ORDER BY e.id DESC LIMIT 8", ACCIONES)]
    return {
        "camara": {"id": "CAM-01", "nombre": "Acceso principal", "giro": fila["giro"],
                   "inclinacion": fila["inclinacion"], "zoom": fila["zoom"]},
        "barrera": {"estado": "subida" if subida else "bajada", "segundos_restantes": max(0, restantes)},
        "intrusion": intrusion,
        "movimientos": movimientos,
        "puede_operar": _puede_operar(usuario),
    }


@router.get("/estado")
def estado(acceso: Acceso = Depends(requiere("acceso", "ver"))):
    _comprobar_area(acceso, "ver")
    with db.conexion() as conn:
        return _estado(conn, acceso.usuario)


class PeticionBarrera(BaseModel):
    accion: Literal["subir", "bajar"]


@router.post("/barrera")
def barrera(datos: PeticionBarrera, acceso: Acceso = Depends(requiere("acceso", "operar"))):
    _comprobar_area(acceso, "operar")
    yo = acceso.usuario
    ahora = _ahora()
    hasta = (ahora + timedelta(seconds=SEGUNDOS_SUBIDA)).strftime(FORMATO) if datos.accion == "subir" else None
    with db.conexion() as conn:
        conn.execute("UPDATE control_acceso SET barrera_subida_hasta = ?, actualizado_en = ?, actualizado_por = ?"
                     " WHERE id = 1", (hasta, ahora.strftime(FORMATO), yo["id"]))
        auditoria.registrar(conn, "barrera_subida" if datos.accion == "subir" else "barrera_bajada", "ok",
                            actor_id=yo["id"], recurso="acceso:barrera",
                            detalle={"segundos": SEGUNDOS_SUBIDA} if hasta else {})
        return _estado(conn, yo)


class PeticionCamara(BaseModel):
    giro: float = Field(ge=-60, le=60)
    inclinacion: float = Field(ge=-20, le=20)
    zoom: float = Field(ge=1, le=4)


@router.post("/camara")
def camara(datos: PeticionCamara, acceso: Acceso = Depends(requiere("acceso", "operar"))):
    _comprobar_area(acceso, "operar")
    yo = acceso.usuario
    with db.conexion() as conn:
        conn.execute("UPDATE control_acceso SET giro = ?, inclinacion = ?, zoom = ?, actualizado_en = ?,"
                     " actualizado_por = ? WHERE id = 1",
                     (datos.giro, datos.inclinacion, datos.zoom, _ahora().strftime(FORMATO), yo["id"]))
        auditoria.registrar(conn, "camara_movida", "ok", actor_id=yo["id"], recurso="acceso:CAM-01",
                            detalle={"giro": datos.giro, "inclinacion": datos.inclinacion, "zoom": datos.zoom})
        return _estado(conn, yo)
