# Resultados de T20 · Pruebas finales e instalación portable

Pruebas del 04/12/2026 sobre `develop` con T19 fusionada (`94b6772`) y los arreglos de esta tarea. Equipo: Windows 11.

| Prueba | Resultado |
|---|---|
| 3 resoluciones, con los 4 roles | Bien, tras arreglar los fallos de la tabla de abajo |
| Histórico de 30 días en menos de 2 s | 0,05 a 0,09 s |
| Ejecutable sin Python ni dependencias | Bien en el mismo equipo con el entorno aislado. **Falta probarlo en otro equipo** |
| Pruebas automáticas | 676 en verde |

## 1. Resoluciones

Cambiando el tamaño de la ventana a 1280×720, 1920×1080 y 2560×1440 (esta última también con la escala de Windows al 150 %). En cada tamaño se han abierto todas las secciones de Supervisor, Técnico, Auditor y Administrador.

| Comprobación | 1280×720 | 1920×1080 | 2560×1440 |
|---|---|---|---|
| Menú lateral | Solo iconos | Completo | Completo |
| Sin scroll horizontal | Sí | Sí | Sí |
| Tarjetas de sensor ajustadas al ancho | Sí | Sí | Sí |
| Nombre y rol en la cabecera y en la barra de estado | Sí | Sí | Sí |

### Supervisor

![Supervisor a 1280×720](t20/supervisor_panel_1280x720.png)
![Supervisor a 1920×1080](t20/supervisor_panel_1920x1080.png)
![Supervisor a 2560×1440](t20/supervisor_panel_2560x1440.png)

### Auditor

![Auditor a 1280×720](t20/auditor_cumplimiento_1280x720.png)
![Auditor a 1920×1080](t20/auditor_cumplimiento_1920x1080.png)
![Auditor a 2560×1440](t20/auditor_cumplimiento_2560x1440.png)

### Administrador en un portátil pequeño

![Administrador a 1280×720](t20/administrador_usuarios_1280x720.png)

## 2. Fallos encontrados y arreglados

| Dónde | Fallo | Ahora |
|---|---|---|
| Administrador · Editar cuenta | El formulario salía siempre con el rol «Supervisor»: al bloquear a un técnico o a un auditor también se le cambiaba el rol | Sale con los datos de la cuenta |
| Menú de iconos (menos de 1366 px) | No se podía cerrar sesión | El botón sigue visible, como icono |
| Barra de umbrales | Si el sensor no tiene umbral bajo (TE-101), la zona normal salía en rojo | Solo se pintan los umbrales que existen |
| Administrador · Mi actividad | Al abrirla se anotaba un «acceso denegado» del propio Administrador, los filtros no hacían nada y exportar no guardaba ningún archivo | Filtros en marcha; verificar y exportar quedan solo para el Auditor |
| Administrador · Usuarios | A 1280 px solo se veía una cuenta, el estado salía cortado y el refresco automático quitaba el filtro | Unas 7 cuentas a la vista, estado entero y filtro conservado |
| Histórico (Supervisor, Técnico y Auditor) | Al abrirlo desde el menú decía «No hay lecturas» hasta pulsar Aplicar | Se abre con los últimos 7 días |
| Histórico · Personalizado | A 1280 px aparecía scroll horizontal | Las fechas van en su propia fila |
| Histórico del Auditor | «Exportar CSV» y «Comparar con» no hacían nada | Comparar funciona y exportar no se ofrece |
| Equipo y tareas, Mi turno | A 1280 px, nombres de técnicos cortados y estados estirados | Nombres enteros y estados con su tamaño |

Las pruebas de estos arreglos están en `tests/test_vistas_sprint4.py`.

## 3. Rendimiento

`tests/test_rendimiento.py` pide el histórico de 30 días de TE-101: pasa (0,3 s contando la preparación). Con la base de demostración completa (311.076 lecturas de los 36 sensores), los 4 sensores del área A1 tardan entre 0,05 y 0,09 s en responder con sus 8.641 lecturas.

## 4. Ejecutable

Construido con `pyinstaller aurea_sentinel.spec` en un entorno con solo `requirements.txt` y Pillow (64 MB). Se ha copiado a una carpeta vacía y se ha abierto sin Python en el `PATH` y con una carpeta de datos nueva:

- Arranca sin pedir que se instale nada: 11,5 s la primera vez (prepara la base de datos) y 5,8 s las siguientes.
- El Técnico inicia sesión y recibe los datos de sus sensores. Supervisor, Auditor y Administrador pasan al segundo factor.
- El simulador (`--simulador`) envía lecturas firmadas y la aplicación las recibe.
- Al cerrar la ventana no queda ningún proceso abierto.

**Pendiente:** abrirlo en un equipo o máquina virtual donde nunca se haya instalado Python.
