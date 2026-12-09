"""Administrador (T19): aprobar cuentas, vínculos Supervisor-Técnico, alta/edición de cuentas y umbrales de sensor.

Las operaciones que cambian identidades o umbrales piden de nuevo el código TOTP de la propia sesión
(reautenticación, sin crear un desafío nuevo): el cambio queda igualmente en el registro de auditoría.
"""
import sqlite3
from typing import Literal

from fastapi import APIRouter, Depends, Query

from .. import auditoria, db, doble_factor, seguridad
from .datos import COLUMNAS_SENSOR, _ficha
from .errores import ErrorNegocio
from .esquemas import (PeticionAltaCuenta, PeticionAltaSensor, PeticionAprobarCuenta, PeticionEditarCuenta,
                       PeticionRechazarCuenta, PeticionUmbrales)
from .permisos import Acceso, requiere

router = APIRouter(prefix="/admin")

MENSAJE_MFA = "El código de verificación no es correcto."
DIAS_SIN_USO = 90


def _reautenticar(conn, usuario_id: int, codigo: str) -> None:
    if not doble_factor.verificar_directo(conn, usuario_id, codigo):
        auditoria.registrar(conn, "reautenticacion_fallida", "denegado", actor_id=usuario_id, recurso="cuenta")
        raise ErrorNegocio(401, MENSAJE_MFA)
    auditoria.registrar(conn, "reautenticacion_mfa", "ok", actor_id=usuario_id, recurso="cuenta")


def _estado_cuenta(fila: dict) -> str:
    if fila["estado"] != "activo":
        return fila["estado"]
    if fila["bloqueado_hasta"]:
        return "bloqueado_temporal"
    if fila["ultimo_acceso"] is None:
        return "activo"
    dias = fila["dias_sin_uso"]
    return "sin_uso" if dias is not None and dias >= DIAS_SIN_USO else "activo"


def _cuenta(fila: dict) -> dict:
    return {"id": fila["id"], "nombre": fila["nombre"], "correo": fila["correo"], "rol": fila["rol"],
            "area": fila["area_codigo"], "supervisor": fila["supervisor_nombre"], "mfa": bool(fila["mfa_activo"]),
            "estado": _estado_cuenta(fila), "motivo": fila["motivo"], "ultimo_acceso": fila["ultimo_acceso"]}


SQL_CUENTAS = (
    "SELECT u.id, u.nombre, u.correo, r.codigo AS rol, a.codigo AS area_codigo, u.motivo,"
    "       u.estado, u.bloqueado_hasta, u.ultimo_acceso, sup.nombre AS supervisor_nombre,"
    "       coalesce(sf.activo, 0) AS mfa_activo,"
    "       CASE WHEN u.ultimo_acceso IS NULL THEN NULL"
    "            ELSE CAST(julianday('now') - julianday(u.ultimo_acceso) AS INTEGER) END AS dias_sin_uso"
    "  FROM usuario u"
    "  JOIN rol r ON r.id = u.rol_id"
    "  LEFT JOIN area a ON a.id = u.area_id"
    "  LEFT JOIN usuario sup ON sup.id = u.supervisor_id"
    "  LEFT JOIN segundo_factor sf ON sf.usuario_id = u.id"
)


@router.get("/cuentas")
def cuentas(rol: Literal["supervisor", "tecnico", "auditor", "administrador"] | None = None,
            estado: Literal["pendiente", "activo", "bloqueado", "rechazado"] | None = None,
            busqueda: str | None = Query(default=None, max_length=120),
            acceso: Acceso = Depends(requiere("cuentas", "ver"))):
    condiciones, params = [], []
    if rol:
        condiciones.append("r.codigo = ?")
        params.append(rol)
    if estado:
        condiciones.append("u.estado = ?")
        params.append(estado)
    if busqueda:
        condiciones.append("(u.nombre LIKE ? OR u.correo LIKE ?)")
        params += [f"%{busqueda}%", f"%{busqueda}%"]
    sql = SQL_CUENTAS + (" WHERE " + " AND ".join(condiciones) if condiciones else "") + " ORDER BY u.nombre"
    with db.conexion() as conn:
        filas = conn.execute(sql, params).fetchall()
    return {"cuentas": [_cuenta(f) for f in filas]}


@router.get("/solicitudes")
def solicitudes(acceso: Acceso = Depends(requiere("cuentas", "ver"))):
    with db.conexion() as conn:
        filas = conn.execute(SQL_CUENTAS + " WHERE u.estado = 'pendiente' ORDER BY u.creado_en").fetchall()
    return {"solicitudes": [_cuenta(f) for f in filas]}


def _usuario_pendiente(conn, usuario_id: int) -> dict:
    fila = conn.execute("SELECT id, estado FROM usuario WHERE id = ?", (usuario_id,)).fetchone()
    if fila is None:
        raise ErrorNegocio(404, "Cuenta no encontrada.")
    if fila["estado"] != "pendiente":
        raise ErrorNegocio(409, "Esta solicitud ya se resolvió.")
    return fila


@router.post("/cuentas/{usuario_id}/aprobar")
def aprobar(usuario_id: int, datos: PeticionAprobarCuenta,
            acceso: Acceso = Depends(requiere("cuentas", "aprobar"))):
    with db.conexion() as conn:
        _usuario_pendiente(conn, usuario_id)
        try:
            conn.execute(
                "UPDATE usuario SET estado = 'activo',"
                "  rol_id = coalesce((SELECT id FROM rol WHERE codigo = ?), rol_id),"
                "  area_id = coalesce((SELECT id FROM area WHERE codigo = ?), area_id),"
                "  supervisor_id = coalesce(?, supervisor_id)"
                " WHERE id = ?",
                (datos.rol, datos.area, datos.supervisor_id, usuario_id))
        except sqlite3.IntegrityError as error:
            raise ErrorNegocio(422, str(error)) from None
        auditoria.registrar(conn, "cuenta_aprobada", "ok", actor_id=acceso.usuario["id"],
                            recurso=f"usuario:{usuario_id}")
    return {"mensaje": "Cuenta aprobada."}


@router.post("/cuentas/{usuario_id}/rechazar")
def rechazar(usuario_id: int, datos: PeticionRechazarCuenta,
            acceso: Acceso = Depends(requiere("cuentas", "aprobar"))):
    with db.conexion() as conn:
        _usuario_pendiente(conn, usuario_id)
        conn.execute("UPDATE usuario SET estado = 'rechazado', motivo = ? WHERE id = ?",
                    (datos.motivo, usuario_id))
        auditoria.registrar(conn, "cuenta_rechazada", "ok", actor_id=acceso.usuario["id"],
                            recurso=f"usuario:{usuario_id}", detalle={"motivo": datos.motivo})
    return {"mensaje": "Cuenta rechazada."}


@router.post("/cuentas", status_code=201)
def crear(datos: PeticionAltaCuenta, acceso: Acceso = Depends(requiere("cuentas", "crear"))):
    problemas = seguridad.comprobar_politica(datos.password)
    if problemas:
        raise ErrorNegocio(422, "La contraseña " + " y ".join(problemas) + ".")
    with db.conexion() as conn:
        _reautenticar(conn, acceso.usuario["id"], datos.codigo_mfa)
        if datos.rol == "tecnico" and datos.supervisor_id is None:
            raise ErrorNegocio(422, "Un técnico necesita un supervisor.")
        if datos.rol == "supervisor" and not datos.area:
            raise ErrorNegocio(422, "Indica el área del supervisor.")
        try:
            fila = conn.execute(
                "INSERT INTO usuario (nombre, correo, password_hash, rol_id, area_id, supervisor_id, estado)"
                " VALUES (?, ?, ?, (SELECT id FROM rol WHERE codigo = ?), (SELECT id FROM area WHERE codigo = ?),"
                "         ?, 'activo') RETURNING id",
                (datos.nombre.strip(), datos.correo.strip(), seguridad.hashear(datos.password), datos.rol,
                 datos.area, datos.supervisor_id if datos.rol == "tecnico" else None)).fetchone()
        except sqlite3.IntegrityError as error:
            if "UNIQUE" in str(error):
                raise ErrorNegocio(409, "Ya existe una cuenta con ese correo.") from None
            raise ErrorNegocio(422, str(error)) from None
        auditoria.registrar(conn, "cuenta_creada", "ok", actor_id=acceso.usuario["id"],
                            recurso=f"usuario:{fila['id']}", detalle={"rol": datos.rol})
    return {"id": fila["id"], "mensaje": "Cuenta creada."}


@router.patch("/cuentas/{usuario_id}")
def editar(usuario_id: int, datos: PeticionEditarCuenta,
          acceso: Acceso = Depends(requiere("cuentas", "editar"))):
    with db.conexion() as conn:
        actual = conn.execute("SELECT id FROM usuario WHERE id = ?", (usuario_id,)).fetchone()
        if actual is None:
            raise ErrorNegocio(404, "Cuenta no encontrada.")
        _reautenticar(conn, acceso.usuario["id"], datos.codigo_mfa)
        try:
            conn.execute(
                "UPDATE usuario SET"
                "  rol_id = coalesce((SELECT id FROM rol WHERE codigo = ?), rol_id),"
                "  area_id = coalesce((SELECT id FROM area WHERE codigo = ?), area_id),"
                "  supervisor_id = coalesce(?, supervisor_id),"
                "  estado = coalesce(?, estado)"
                " WHERE id = ?",
                (datos.rol, datos.area, datos.supervisor_id, datos.estado, usuario_id))
        except sqlite3.IntegrityError as error:
            raise ErrorNegocio(422, str(error)) from None
        auditoria.registrar(conn, "cuenta_editada", "ok", actor_id=acceso.usuario["id"],
                            recurso=f"usuario:{usuario_id}",
                            detalle={k: v for k, v in datos.model_dump().items() if k != "codigo_mfa"})
    return {"mensaje": "Cuenta actualizada."}


@router.get("/vinculos")
def vinculos(acceso: Acceso = Depends(requiere("vinculos", "ver"))):
    """Mapa Supervisor → Técnicos, agrupado por área, para las 9 áreas."""
    with db.conexion() as conn:
        supervisores = conn.execute(
            "SELECT u.id, u.nombre, a.codigo AS area_codigo FROM usuario u JOIN rol r ON r.id = u.rol_id"
            "  JOIN area a ON a.id = u.area_id"
            " WHERE r.codigo = 'supervisor' AND u.estado = 'activo' ORDER BY a.codigo, u.nombre").fetchall()
        tecnicos = conn.execute(
            "SELECT u.id, u.nombre, u.supervisor_id FROM usuario u JOIN rol r ON r.id = u.rol_id"
            " WHERE r.codigo = 'tecnico' AND u.estado = 'activo' ORDER BY u.nombre").fetchall()
    por_supervisor: dict[int, list[str]] = {}
    for t in tecnicos:
        por_supervisor.setdefault(t["supervisor_id"], []).append(t["nombre"])
    areas: dict[str, list[dict]] = {}
    for s in supervisores:
        areas.setdefault(s["area_codigo"], []).append(
            {"supervisor": s["nombre"], "tecnicos": por_supervisor.get(s["id"], [])})
    return {"areas": areas}


@router.post("/sensores", status_code=201)
def alta_sensor(datos: PeticionAltaSensor, acceso: Acceso = Depends(requiere("sensores", "crear"))):
    with db.conexion() as conn:
        _reautenticar(conn, acceso.usuario["id"], datos.codigo_mfa)
        orden = [v for v in (datos.min_fisico, datos.alarma_bajo, datos.aviso_bajo, datos.aviso_alto,
                             datos.alarma_alto, datos.max_fisico) if v is not None]
        if orden != sorted(orden) or len(set(orden)) != len(orden):
            raise ErrorNegocio(422, "Los umbrales deben cumplir mínimo < alarma baja < aviso bajo < "
                                    "aviso alto < alarma alta < máximo, dentro del rango físico del transmisor.")
        if not datos.min_fisico <= datos.valor_nominal <= datos.max_fisico:
            raise ErrorNegocio(422, "El valor nominal debe estar dentro del rango físico del transmisor.")
        try:
            fila = conn.execute(
                "INSERT INTO sensor (tag, nombre, magnitud, unidad, area_id, valor_nominal, min_fisico, max_fisico,"
                "  aviso_bajo, alarma_bajo, aviso_alto, alarma_alto)"
                " VALUES (?, ?, ?, ?, (SELECT id FROM area WHERE codigo = ?), ?, ?, ?, ?, ?, ?, ?) RETURNING id",
                (datos.tag, datos.nombre, datos.magnitud, datos.unidad, datos.area, datos.valor_nominal,
                 datos.min_fisico, datos.max_fisico, datos.aviso_bajo, datos.alarma_bajo, datos.aviso_alto,
                 datos.alarma_alto)).fetchone()
        except sqlite3.IntegrityError as error:
            if "UNIQUE" in str(error):
                raise ErrorNegocio(409, "Ya existe un sensor con ese tag.") from None
            raise ErrorNegocio(422, str(error)) from None
        conn.execute(
            "INSERT INTO historial_umbral (sensor_id, usuario_id, aviso_bajo_despues, alarma_bajo_despues,"
            "  aviso_alto_despues, alarma_alto_despues, justificacion)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (fila["id"], acceso.usuario["id"], datos.aviso_bajo, datos.alarma_bajo, datos.aviso_alto,
             datos.alarma_alto, datos.justificacion))
        auditoria.registrar(conn, "sensor_creado", "ok", actor_id=acceso.usuario["id"], recurso=f"sensor:{datos.tag}",
                            detalle={"justificacion": datos.justificacion, "area": datos.area})
        sensor = conn.execute(f"SELECT {COLUMNAS_SENSOR} FROM sensor s JOIN area a ON a.id = s.area_id"
                              f" WHERE s.id = ?", (fila["id"],)).fetchone()
    return _ficha(sensor) | {"activo": True}


def _sensor_por_tag(conn, tag: str) -> dict:
    fila = conn.execute(f"SELECT {COLUMNAS_SENSOR} FROM sensor s JOIN area a ON a.id = s.area_id"
                        f" WHERE s.tag = ?", (tag,)).fetchone()
    if fila is None:
        raise ErrorNegocio(404, "Sensor no encontrado.")
    return fila


@router.get("/sensores/{tag}/historial")
def historial(tag: str, acceso: Acceso = Depends(requiere("sensores", "ver"))):
    with db.conexion() as conn:
        sensor = _sensor_por_tag(conn, tag)
        filas = conn.execute(
            "SELECT h.instante, u.nombre AS usuario, h.aviso_bajo_antes, h.aviso_bajo_despues,"
            "       h.alarma_bajo_antes, h.alarma_bajo_despues, h.aviso_alto_antes, h.aviso_alto_despues,"
            "       h.alarma_alto_antes, h.alarma_alto_despues, h.justificacion"
            "  FROM historial_umbral h JOIN usuario u ON u.id = h.usuario_id"
            " WHERE h.sensor_id = ? ORDER BY h.id DESC", (sensor["id"],)).fetchall()
    return {"sensor": sensor["tag"], "cambios": filas}


@router.patch("/sensores/{tag}/umbrales")
def editar_umbrales(tag: str, datos: PeticionUmbrales, acceso: Acceso = Depends(requiere("sensores", "editar"))):
    with db.conexion() as conn:
        sensor = _sensor_por_tag(conn, tag)
        _reautenticar(conn, acceso.usuario["id"], datos.codigo_mfa)

        nuevos = {"aviso_bajo": datos.aviso_bajo if datos.aviso_bajo is not None else sensor["aviso_bajo"],
                 "alarma_bajo": datos.alarma_bajo if datos.alarma_bajo is not None else sensor["alarma_bajo"],
                 "aviso_alto": datos.aviso_alto if datos.aviso_alto is not None else sensor["aviso_alto"],
                 "alarma_alto": datos.alarma_alto if datos.alarma_alto is not None else sensor["alarma_alto"]}
        orden = [v for v in (sensor["min_fisico"], nuevos["alarma_bajo"], nuevos["aviso_bajo"],
                             nuevos["aviso_alto"], nuevos["alarma_alto"], sensor["max_fisico"]) if v is not None]
        if orden != sorted(orden) or len(set(orden)) != len(orden):
            raise ErrorNegocio(422, "Los umbrales deben cumplir mínimo < alarma baja < aviso bajo < "
                                    "aviso alto < alarma alta < máximo, dentro del rango físico del transmisor.")
        try:
            conn.execute(
                "UPDATE sensor SET aviso_bajo = ?, alarma_bajo = ?, aviso_alto = ?, alarma_alto = ? WHERE id = ?",
                (nuevos["aviso_bajo"], nuevos["alarma_bajo"], nuevos["aviso_alto"], nuevos["alarma_alto"],
                 sensor["id"]))
        except sqlite3.IntegrityError as error:
            raise ErrorNegocio(422, str(error)) from None
        conn.execute(
            "INSERT INTO historial_umbral (sensor_id, usuario_id, aviso_bajo_antes, aviso_bajo_despues,"
            "  alarma_bajo_antes, alarma_bajo_despues, aviso_alto_antes, aviso_alto_despues,"
            "  alarma_alto_antes, alarma_alto_despues, justificacion)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (sensor["id"], acceso.usuario["id"], sensor["aviso_bajo"], nuevos["aviso_bajo"],
             sensor["alarma_bajo"], nuevos["alarma_bajo"], sensor["aviso_alto"], nuevos["aviso_alto"],
             sensor["alarma_alto"], nuevos["alarma_alto"], datos.justificacion))
        auditoria.registrar(conn, "umbral_modificado", "ok", actor_id=acceso.usuario["id"], recurso=f"sensor:{tag}",
                            detalle={"justificacion": datos.justificacion, **nuevos})
    return _ficha(sensor | nuevos)
