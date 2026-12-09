-- AUREA Sentinel · Administrador: historial de cambios de umbral (Sprint 4, T19)

CREATE TABLE historial_umbral (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    sensor_id       INTEGER NOT NULL REFERENCES sensor (id),
    usuario_id      INTEGER NOT NULL REFERENCES usuario (id),
    instante        TEXT NOT NULL DEFAULT (datetime('now')),
    aviso_bajo_antes    REAL,
    aviso_bajo_despues  REAL,
    alarma_bajo_antes   REAL,
    alarma_bajo_despues REAL,
    aviso_alto_antes    REAL,
    aviso_alto_despues  REAL,
    alarma_alto_antes   REAL,
    alarma_alto_despues REAL,
    justificacion   TEXT NOT NULL CHECK (length(trim(justificacion)) >= 10)
);
CREATE INDEX historial_umbral_sensor_idx ON historial_umbral (sensor_id, instante DESC);
