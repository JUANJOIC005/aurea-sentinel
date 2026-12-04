"""Auditor (T19): panel de cumplimiento (mockup 10) con indicadores agregados de los últimos 30 días.

Nada de valores de proceso en tiempo real: solo agregados y eventos de seguridad, igual que el resto
de la ventana del Auditor (ámbito «todo», agregados).
"""
from .. import auditoria, config, db
from .datos import COLUMNAS_SENSOR
from .permisos import Acceso, requiere
from fastapi import APIRouter, Depends

router = APIRouter()

EVENTOS_FALLO_LOGIN = ("login", "login_primer_paso", "2fa_fallido")


@router.get("/cumplimiento/resumen")
def resumen(acceso: Acceso = Depends(requiere("cumplimiento", "ver"))):
    with db.conexion() as conn:
        privilegiadas = conn.execute(
            "SELECT count(*) AS n FROM usuario u JOIN rol r ON r.id = u.rol_id"
            " WHERE u.estado = 'activo' AND r.codigo IN ('supervisor', 'auditor', 'administrador')").fetchone()["n"]
        con_mfa = conn.execute(
            "SELECT count(*) AS n FROM usuario u JOIN rol r ON r.id = u.rol_id"
            "  JOIN segundo_factor sf ON sf.usuario_id = u.id AND sf.activo = 1"
            " WHERE u.estado = 'activo' AND r.codigo IN ('supervisor', 'auditor', 'administrador')").fetchone()["n"]

        marcas = ",".join("?" * len(EVENTOS_FALLO_LOGIN))
        logins_fallidos = conn.execute(
            f"SELECT count(*) AS n FROM evento_auditoria WHERE accion IN ({marcas})"
            f"  AND resultado IN ('fallo', 'denegado') AND instante >= datetime('now', '-30 days')",
            EVENTOS_FALLO_LOGIN).fetchone()["n"]
        bloqueos_temporales = conn.execute(
            "SELECT count(*) AS n FROM evento_auditoria WHERE accion = 'login'"
            "  AND detalle LIKE '%cuenta_bloqueada%' AND instante >= datetime('now', '-30 days')").fetchone()["n"]

        lecturas_rechazadas = conn.execute(
            "SELECT count(*) AS n FROM evento_auditoria WHERE accion = 'lectura_rechazada'"
            "  AND instante >= datetime('now', '-30 days')").fetchone()["n"]

        cambios_config = conn.execute(
            "SELECT count(*) AS n FROM evento_auditoria"
            " WHERE accion IN ('umbral_modificado', 'cuenta_editada', 'cuenta_aprobada', 'cuenta_rechazada',"
            "                   'cuenta_creada') AND instante >= datetime('now', '-30 days')").fetchone()["n"]
        con_reautenticacion = conn.execute(
            "SELECT count(*) AS n FROM evento_auditoria"
            " WHERE accion IN ('umbral_modificado', 'cuenta_editada', 'cuenta_creada')"
            "   AND instante >= datetime('now', '-30 days')").fetchone()["n"]

        integridad = auditoria.verificar(conn)

        serie = conn.execute(
            "SELECT date(instante) AS dia,"
            "       sum(accion = 'login' AND resultado IN ('fallo', 'denegado')) AS login_fallido,"
            "       sum(accion = '2fa_fallido') AS mfa_fallido,"
            "       sum(accion = 'lectura_rechazada') AS lectura_rechazada,"
            "       sum(accion IN ('umbral_modificado', 'cuenta_editada')) AS cambio_config"
            "  FROM evento_auditoria WHERE instante >= datetime('now', '-30 days')"
            " GROUP BY dia ORDER BY dia").fetchall()

        disponibilidad = []
        for area in conn.execute("SELECT codigo, nombre FROM area ORDER BY codigo").fetchall():
            fila = conn.execute(
                f"SELECT count(*) AS n, coalesce(sum(l.valida), 0) AS validas"
                f"  FROM lectura l JOIN sensor s ON s.id = l.sensor_id JOIN area a ON a.id = s.area_id"
                f" WHERE a.codigo = ? AND l.instante >= datetime('now', '-24 hours')", (area["codigo"],)).fetchone()
            pct = round(100 * fila["validas"] / fila["n"], 1) if fila["n"] else None
            disponibilidad.append({"area": area["codigo"], "nombre": area["nombre"], "pct_validas": pct})

    return {
        "cobertura_mfa": {"cuentas_privilegiadas": privilegiadas, "con_mfa": con_mfa,
                          "pct": round(100 * con_mfa / privilegiadas, 1) if privilegiadas else None},
        "logins_fallidos_30d": logins_fallidos, "bloqueos_temporales_30d": bloqueos_temporales,
        "lecturas_rechazadas_30d": lecturas_rechazadas,
        "cambios_configuracion_30d": cambios_config, "con_reautenticacion_30d": con_reautenticacion,
        "integridad_registro": integridad,
        "eventos_30d": serie,
        "disponibilidad_por_area": disponibilidad,
    }
