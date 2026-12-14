-- AUREA Sentinel · sensores de entorno y seguridad en bases de datos creadas antes de tenerlos en el catálogo
-- (en una base nueva ya los crea 002_catalogo y aquí no se inserta nada)

INSERT OR IGNORE INTO sensor
    (tag, nombre, magnitud, unidad, area_id, valor_nominal, min_fisico, max_fisico,
     aviso_bajo, alarma_bajo, aviso_alto, alarma_alto)
VALUES
    -- A7 · detección de incendio en la sala del diésel (intensidad de la radiación UV/IR de llama)
    ('BT-705', 'Detección de llama en la sala del diésel','Llama', '%',     7,     1.5,     0,    100,    NULL,  NULL,    15.0,    30.0),
    -- A8 · entorno exterior y aire de la sala de control
    ('MT-805', 'Humedad exterior',                 'Humedad',     '%',      8,    65.0,     0,    100,    NULL,  NULL,    92.0,    98.0),
    ('AT-806', 'Calidad del aire en la sala de control (CO₂)','Calidad del aire','ppm', 8, 650.0, 0, 5000, NULL, NULL, 1000.0, 1500.0),
    -- A9 · cámara del acceso principal (personas no identificadas detectadas por la cámara)
    ('XT-905', 'Cámara de acceso principal',       'Intrusión',   '1/min',  9,     0.0,     0,     60,    NULL,  NULL,     1.0,     3.0);
