# AUREA Sentinel · Memoria final

Equipo AUREA AUDIT · Proyecto de Ingeniería I · Sprints 1 a 4 (19/10/2026 – 13/12/2026)

Esta memoria cierra el proyecto. Cuenta qué es AUREA Sentinel, cómo se ha trabajado, cómo está hecho, qué se entregó en cada sprint y qué se ha probado. El detalle técnico (instalación, uso, claves, estructura de carpetas, tabla de permisos y lista de pruebas) está en `DOCUMENTACION.md`; aquí se resume y se remite a él.

---

## 1. Introducción y objetivos

**Qué es.** AUREA Sentinel es una aplicación de escritorio para vigilar los sensores de una central nuclear ficticia, Valdecierzo. Recoge lecturas de 36 sensores repartidos en 9 áreas, avisa cuando una lectura sale de sus umbrales, reparte el trabajo entre el personal y deja un registro de lo que ocurre que no se puede alterar sin que se note.

**Para quién.** Cuatro roles, cada uno con su propia vista y sus propios permisos:
- **Supervisor:** ve el panel de su área, el histórico, las alarmas y su equipo; asigna tareas a sus técnicos.
- **Técnico:** ve sus sensores y sus tareas y registra incidencias y lecturas manuales.
- **Auditor:** consulta el registro de actividad, comprueba que no se ha manipulado, lo exporta y ve el panel de cumplimiento.
- **Administrador:** aprueba y gestiona cuentas, vincula técnicos con supervisores y da de alta sensores y edita sus umbrales.

**Objetivos del proyecto.**
1. Un sistema que funcione de verdad en un solo equipo, sin servidor externo, sin nube y sin instalar nada: se abre con doble clic.
2. Seguridad por diseño: contraseñas con Argon2id, segundo factor, permisos comprobados en cada petición, lecturas firmadas y registro de auditoría verificable.
3. Un proyecto ordenado, probado y documentado, que otra persona pueda mantener (HU-15).

---

## 2. Metodología

**Scrum, en cuatro sprints de dos semanas:**

| Sprint | Fechas | Objetivo | Tareas |
|---|---|---|---|
| 1 | 19/10 – 01/11 | Base del sistema | T01 a T10 |
| 2 | 02/11 – 15/11 | Seguridad de acceso, lecturas firmadas, 30 días de datos y panel del Supervisor | T11 a T14 |
| 3 | 16/11 – 29/11 | Trabajo entre roles y registro de actividad verificable | T15 a T18 |
| 4 | 30/11 – 13/12 | Auditor y Administrador; pruebas finales, instalación portable y memoria | T19 y T20 |

**Roles.** Sergio García es el Product Owner. El Scrum Master rota en cada sprint: Juan José Ibáñez (Sprint 1), Gonzalo Revuelta (Sprint 2), Itzel Fajardo (Sprint 3) y Sergio García (Sprint 4). El Scrum Master del sprint revisa y fusiona las pull request, lleva el tablero y las actas y entrega el proyecto.

**Flujo de trabajo en GitHub.** Cada tarea tiene su issue (#1 a #20) y su rama `tarea/Txx`. Se entra en `develop` con una pull request que cierra la issue y que revisa el Scrum Master; al cerrar el sprint, `develop` pasa a `main` y el ejecutable compilado va a `production`. Nadie toca `main` ni `production` directamente. Cuando varias tareas comparten archivos, se suben en un orden fijado de antemano (`Orden de integración`). En el Sprint 4, cada tarea la suben dos personas sobre la misma rama (T19: Sergio y Juan José; T20: Itzel y Gonzalo).

**Tablero Kanban.** Con las columnas *Sprint Backlog · To Do · Doing · Done*, con una captura al inicio y otra al final de cada sprint.

**Reparto de horas.** El Product Backlog fija 120 h por sprint (4 personas × 30 h), es decir, **480 h estimadas** en total:

| Sprint | Horas estimadas | De ellas, tareas | De ellas, Scrum y actas |
|---|---|---|---|
| 1 | 120 | 104 | 16 |
| 2 | 120 | 104 | 16 |
| 3 | 120 | 104 | 16 |
| 4 | 120 | 104 (T19: 52, T20: 52) | 16 |

Las horas reales de cada tarea las anota cada persona en el Product Backlog (Excel), que se entrega con el resto de la documentación.

**Actas.** Una por reunión, con fecha, lugar, asistentes y acuerdos reales, firmadas por los cuatro: las del Sprint 1, la nº 04 a 07 (Sprint 2) y la nº 08 a 12 (Sprint 3). Las del Sprint 4 las redacta Sergio al cerrar el sprint.

---

## 3. Arquitectura

**MVC en tres capas**, todo dentro de un único programa:

| Capa | Tecnología | Dónde |
|---|---|---|
| Vista y controlador (ventanas) | PySide6 | `cliente/` |
| Módulo de datos interno (API) | FastAPI, solo escucha en `127.0.0.1` | `servidor/api/` |
| Base de datos | SQLite, un único archivo | `servidor/` y `servidor/migrations/` |

El *modelo* guarda los datos y habla con el módulo de datos, la *vista* son las ventanas y el *controlador* las conecta. Ninguna ventana toca la base de datos: todo pasa por el módulo de datos, que es el que decide qué se devuelve. Las gráficas se dibujan con `QPainter`, sin librerías añadidas.

**Simulador.** `simulador/` genera lecturas de los 36 sensores con un modelo físico y las envía firmadas. La primera vez que se abre la aplicación se cargan 30 días de histórico (unas 311.000 lecturas) con una semilla fija.

**Lo añadido en el Sprint 4 (T19):**
- `servidor/api/administracion.py`: aprobar y rechazar cuentas, crear y editar cuentas, vínculos Supervisor–Técnico, alta de sensores y edición de umbrales con su historial.
- `servidor/api/cumplimiento.py`: panel de cumplimiento del Auditor con indicadores de los últimos 30 días.
- `servidor/migrations/004_administrador.sql`: tabla `historial_umbral` (cada cambio guarda los valores antes y después, quién lo hizo y una justificación de al menos 10 caracteres).
- Cuatro ventanas nuevas: gestión de usuarios y de sensores (Administrador), registro de auditoría y panel de cumplimiento (Auditor), más el diálogo de reautenticación.

**Ejecutable.** `AUREA Sentinel.exe` lo construye GitHub Actions con PyInstaller, después de pasar las pruebas. Está en la rama `production`.

---

## 4. Seguridad

Qué se hace y en qué sprint llegó:

| Medida | Cómo | Sprint |
|---|---|---|
| Contraseñas | Solo se guarda su hash Argon2id; mínimo de 12 caracteres y lista de contraseñas filtradas | 1 |
| Login | Mismo mensaje y mismo tiempo de respuesta con cualquier fallo; bloqueo de 15 minutos tras 5 fallos | 1 |
| Sesión | Token aleatorio de 256 bits, solo su hash en la base, caducidad por rol | 1 |
| Registro de eventos | La base impide `UPDATE` y `DELETE` sobre el registro de auditoría | 1 |
| Permisos | Tabla por rol, área y vínculo comprobada en cada petición; lo que no está en la tabla está prohibido y se anota | 2 |
| Doble factor | Código TOTP de 6 dígitos (RFC 6238) para Supervisor, Auditor y Administrador, con QR en la primera vez | 2 |
| Lecturas firmadas | HMAC-SHA256 de cada envío con marca de tiempo; se rechazan firmas falsas, valores imposibles y fechas falsas | 2 |
| Registro encadenado | Cada evento guarda la huella SHA-256 del anterior; la verificación dice cuál es el primer evento cambiado o borrado | 3 |
| Exportación firmada | CSV del registro con firma HMAC-SHA256 con una clave que no está en el repositorio, y comprobación de la firma | 3 |
| Reautenticación | Para crear y editar cuentas, dar de alta sensores y cambiar umbrales, el Administrador repite su código TOTP; el intento, correcto o fallido, queda en el registro | 4 |
| Cambios de umbral | Exigen una justificación y guardan el valor anterior y el nuevo | 4 |

**Por qué la reautenticación (HU-10 y HU-11).** Cambiar una identidad o un umbral de alarma es lo que más daño puede hacer si alguien deja una sesión abierta. Por eso el Administrador, aunque ya tenga sesión, tiene que volver a demostrar que es él.

**Las pruebas de seguridad.** En el Sprint 2, T14 probó 40 intentos de ver datos de otra área o de otro rol y 30 de colar lecturas falsas; el resultado de cada caso está en `docs/Resultados T14.md`.

---

## 5. Resultados por sprint

| Sprint | Entregado | Pruebas en verde al cierre |
|---|---|---|
| 1 | T01 repositorio y ramas · T02 esqueleto MVC · T03 base de datos y 36 sensores · T04 login con Argon2id · T05 registro pendiente · T06 simulador · T07 ventana base · T08 ventanas de login y registro · T09 análisis de amenazas y tabla de permisos · T10 pruebas de login. En `main` con la PR #32 (`v0.1.0`) | 144 |
| 2 | T11 permisos y doble factor (#52) · T12 lecturas firmadas y 30 días de datos (#53) · T13 panel del Supervisor e histórico (#54) · T14 pruebas de permisos y de lecturas falsas (#55). Fusionadas el 12/11 | 486 (+342) |
| 3 | T15 tareas, incidencias y alarmas (#65) · T16 registro de auditoría encadenado y exportación (#68) · T17 ventanas Equipo y tareas, Mi turno e incidencia (#66) · T18 pruebas de integración y manual (#64). Fusionadas el 25/11 | 594 (+108) |
| 4 | T19 Auditor y Administrador, servidor y ventanas (#73, fusionada el 04/12) · T20 pruebas finales, instalación portable, memoria y guion de la defensa (#74, en revisión) | 676 (+82) |

**Quién hizo qué, según las pull request:**

| Persona | Tareas |
|---|---|
| Sergio García | T02, T04, T05, T11, T15 y el servidor de T19 |
| Gonzalo Revuelta | T03, T06, T12, T16 y la memoria y el guion de T20 |
| Juan José Ibáñez | T07, T08, T13, T17 y las ventanas de T19 |
| Itzel Fajardo | T01, T09, T10, T14, T18 y las pruebas finales y la instalación de T20 |

**Las 676 pruebas del cierre:** 144 del Sprint 1, 342 del Sprint 2, 108 del Sprint 3 y 82 del Sprint 4 (58 de T19 y 24 de T20).

---

## 6. Pruebas y validación

**Pruebas automáticas.** 676 en verde. Nunca tocan los datos del usuario: cada una usa una base SQLite temporal, que se recrea desde cero. La cobertura de `servidor`, `simulador`, `cliente/modelo` y `cliente/controlador` fue del 94 % al cierre del Sprint 3 (el requisito RNF-08 pide al menos el 70 %). La tabla de pruebas por archivo está en `DOCUMENTACION.md`.

**Tres resoluciones (T20, 04/12/2026).** Se cambió el tamaño de la ventana a 1280×720, 1920×1080 y 2560×1440 (esta última también con la escala de Windows al 150 %) y en cada una se abrieron todas las secciones de los cuatro roles.

| Comprobación | 1280×720 | 1920×1080 | 2560×1440 |
|---|---|---|---|
| Menú lateral | Solo iconos | Completo | Completo |
| Sin scroll horizontal | Sí | Sí | Sí |
| Tarjetas de sensor ajustadas al ancho | Sí | Sí | Sí |
| Nombre y rol en la cabecera y en la barra de estado | Sí | Sí | Sí |

Capturas del Supervisor, del Auditor y del Administrador en cada tamaño: `docs/Resultados T20.md`.

**Fallos que encontraron estas pruebas y que se arreglaron** (la lista completa está en `docs/Resultados T20.md`):
- Al editar una cuenta, el formulario salía siempre con el rol Supervisor: bloquear a un técnico le cambiaba el rol.
- Con la ventana por debajo de 1366 px no se podía cerrar sesión.
- La barra de umbrales pintaba en rojo la zona normal de los sensores sin umbral bajo.
- El histórico decía «No hay lecturas» hasta pulsar Aplicar.
- Al abrir «Mi actividad» el Administrador se anotaba a sí mismo un acceso denegado.
- En 1280 px se cortaban nombres, estados y tablas en varias ventanas.

Los arreglos tienen sus pruebas en `tests/test_vistas_sprint4.py`.

**Rendimiento.** El histórico de 30 días de un sensor responde en menos de 0,1 s con la base de demostración completa (311.076 lecturas; 4 sensores del área A1, 8.641 lecturas, entre 0,05 y 0,09 s). El requisito es de menos de 2 s. La prueba automática está en `tests/test_rendimiento.py`.

**Instalación.** El ejecutable, construido con solo `requirements.txt` y Pillow (64 MB), se copió a una carpeta vacía y se abrió sin Python en el `PATH` y con una carpeta de datos nueva: arranca sin pedir nada (11,5 s la primera vez, 5,8 s después), el Técnico inicia sesión y recibe sus datos, los otros tres roles llegan al segundo factor, el simulador envía lecturas firmadas y al cerrar no queda ningún proceso abierto.
**Falta probarlo en un equipo donde nunca se haya instalado Python**; es lo único pendiente de esta prueba.

**Pruebas anteriores con el `.exe`.** El del Sprint 2 se probó en Windows 11 el 17/11/2026: primer arranque, login, segundo factor con una aplicación autenticadora, permisos y simulador.

---

## 7. Conclusiones y trabajo futuro

**Lo que queda por hacer** (límites que el equipo conoce y ha dejado anotados):
- **El secreto del segundo factor se guarda en claro en la base local**, protegido por el sistema operativo. En una instalación con varios equipos habría que cifrarlo.
- **No hay cifrado en la comunicación** porque todo es local (`127.0.0.1`). Si los datos salieran del equipo, haría falta TLS.
- **El ejecutable no está firmado digitalmente**, así que Windows avisa la primera vez.
- **Las cuentas de demostración tienen una contraseña pública** (a propósito, para que el profesor abra la aplicación sin preparar nada). Una instalación real no debe sembrar cuentas con una contraseña conocida.
- **El formulario de registro lista a los supervisores antes de iniciar sesión**, como en el mockup. Enseña nombres a quien aún no se ha identificado.
- **Con una firma válida, la ingesta acepta `true` o un número escrito como texto** (lo encontró T14). La corrección propuesta es declarar el campo como número estricto.
- **Diferencias deliberadas con los mockups**: la cabecera dice «Servidor conectado», no se muestra «MFA verificado» en el pie, no hay «TLS 1.3» en la barra de estado y la incidencia no adjunta ficheros.
- El logo oficial es una imagen de 590×475 px; convendría tener el original en vector.

**Lo que ha enseñado el proceso:**
- **Los entregables de gestión cuentan tanto como el código.** El Sprint 1 no entregó el Product Backlog ni la lista de requisitos; desde el Sprint 2 se actualizan al cierre de cada sprint, junto con las actas.
- **Los archivos compartidos obligan a un orden.** `servidor/api/main.py` y `servidor/api/permisos.py` los tocan casi todas las tareas, así que cada sprint tuvo su `Orden de integración` y cada versión incluía la anterior.
- **Probar con todos los roles y varios tamaños encuentra fallos que las pruebas automáticas no ven.** Las pruebas finales del Sprint 4 destaparon el fallo de «editar cuenta cambia el rol» y los cortes de pantalla a 1280 px.
- **La revisión por otra persona es una regla del flujo**: en cada sprint, el Scrum Master revisa y fusiona las pull request y nadie fusiona la suya. En el Sprint 4 el reparto previsto era que Itzel revisara T19 y Sergio revisara T20.
- **El Scrum Master rotativo** obliga a que todos entiendan el flujo completo (ramas, pull request, tablero y actas), no solo su parte del código.
