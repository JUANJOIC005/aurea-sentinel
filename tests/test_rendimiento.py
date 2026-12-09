"""T20 · Rendimiento: el histórico de 30 días debe responder en menos de 2 s (requisito del Sprint 4)."""
import time

from tests import ayudas


def test_historico_30_dias_responde_en_menos_de_2_segundos(api, entrar, crear_usuario, conexion):
    crear_usuario("Laura Méndez Ortiz", "laura.mendez@cn-valdecierzo.es", "supervisor", "A1")
    ayudas.sembrar(conexion, "TE-101", [325.0 + (i % 7) * 0.1 for i in range(30 * 24 * 12)], paso_s=300)

    token, _ = entrar("laura.mendez@cn-valdecierzo.es")
    cab = {"Authorization": f"Bearer {token}"}

    inicio = time.perf_counter()
    r = api.get("/lecturas/historico", params={"tag": "TE-101", "horas": 24 * 30}, headers=cab)
    duracion = time.perf_counter() - inicio

    assert r.status_code == 200
    assert r.json()["resumen"]["lecturas"] >= 30 * 24 * 12 - 10
    assert duracion < 2.0, f"Tardó {duracion:.2f} s, debe ser menos de 2 s"
