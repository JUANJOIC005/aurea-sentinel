"""Servidor API de AUREA Sentinel.

    ./run.sh servidor        (o: python -m uvicorn servidor.api.main:app)
"""
from fastapi import FastAPI

from . import administracion, auth, control_acceso, cumplimiento, datos, errores, ingesta, publico, registro, segundo_factor, trabajo

app = FastAPI(title="AUREA Sentinel", version="0.4.0")
errores.instalar(app)
app.include_router(auth.router)
app.include_router(segundo_factor.router)
app.include_router(publico.router)
app.include_router(datos.router)
app.include_router(ingesta.router)
app.include_router(trabajo.router)
app.include_router(registro.router)
app.include_router(administracion.router)
app.include_router(cumplimiento.router)
app.include_router(control_acceso.router)


@app.get("/salud")
def salud():
    return {"estado": "ok"}
