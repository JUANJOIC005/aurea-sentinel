-- AUREA Sentinel · control del acceso principal: posición de la cámara CAM-01 y barrera de entrada
-- Una sola fila. La barrera está subida mientras «barrera_subida_hasta» sea posterior a ahora; después baja sola.

CREATE TABLE control_acceso (
    id                    INTEGER PRIMARY KEY CHECK (id = 1),
    giro                  REAL NOT NULL DEFAULT 0 CHECK (giro BETWEEN -60 AND 60),
    inclinacion           REAL NOT NULL DEFAULT 0 CHECK (inclinacion BETWEEN -20 AND 20),
    zoom                  REAL NOT NULL DEFAULT 1 CHECK (zoom BETWEEN 1 AND 4),
    barrera_subida_hasta  TEXT,
    actualizado_en        TEXT NOT NULL DEFAULT (datetime('now')),
    actualizado_por       INTEGER REFERENCES usuario (id)
);

INSERT INTO control_acceso (id) VALUES (1);
