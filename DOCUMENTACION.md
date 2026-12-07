# AUREA Sentinel · Documentación del Sprint 4

Qué se ha hecho, cómo se ha instalado, cómo se usa y qué falta. Está escrito para poder repetirlo en otro equipo. Recoge el Sprint 1 (la base), el Sprint 2 (seguridad de acceso, lecturas firmadas, 30 días de datos y panel del Supervisor), el Sprint 3 (trabajo entre roles y registro de actividad verificable) y el Sprint 4 (Auditor y Administrador, pruebas finales y memoria). La memoria final y el guion de la defensa son un documento aparte, para Canvas, y no van en el repositorio.

---

## 1. Estado del proyecto

**Sprint 1 · T01 a T10.** Hechas, probadas y fusionadas en `main` (PR #32, etiqueta `v0.1.0`): repositorio y ramas, esqueleto MVC, base de datos y migraciones, login con Argon2id, registro pendiente, simulador v1, ventana base, ventanas de login y registro, análisis de amenazas con tabla de permisos y pruebas de login.

**Sprint 2 · T11 a T14.** Hechas, probadas y fusionadas el 12/11/2026 (pull request #52 a #55) y en `main` desde el 13/11 (#59).

| Tarea | Responsable | Qué es | Estado |
|---|---|---|---|
| T11 | Sergio | Permisos por rol y área + doble factor | Hecho. Código de 6 dígitos (TOTP) con QR para Supervisor, Auditor y Administrador; el servidor aplica la tabla de permisos de T09 en cada petición y anota lo denegado; 128 pruebas |
| T12 | Gonzalo | Lecturas firmadas y 30 días de datos | Hecho. API de ingesta con firma HMAC-SHA256, rechazo de firmas falsas, valores imposibles y fechas falsas, alarmas que se abren, escalan y cierran solas, y 30 días de histórico; 49 pruebas |
| T13 | Juan José | Doble factor, panel del Supervisor e histórico | Hecho. Ventana 03 (código y QR), ventana 04 (panel con tarjetas, indicadores, alarmas y equipo) y ventana 05 (histórico con gráfica, tabla y CSV); 91 pruebas |
| T14 | Itzel | Pruebas de permisos y de lecturas falsas | Hecho. 40 intentos de ver datos de otra área o de otro rol y 30 de colar lecturas falsas, con el resultado anotado en `docs/Resultados T14.md`; 74 pruebas |

**Sprint 3 · T15 a T18.** Hechas, probadas y fusionadas en `develop` el 25/11/2026, todas antes de su fecha límite: T15 (pull request #65), T16 (#68), T17 (#66) y T18 (#64).

| Tarea | Responsable | Qué es | Estado |
|---|---|---|---|
| T15 | Sergio | Tareas, incidencias y alarmas (servidor) | Hecho. El Supervisor asigna tareas a sus técnicos sobre sensores de su área; el Técnico cambia el estado de las suyas y registra incidencias y lecturas manuales de sus sensores; el Supervisor reconoce las alarmas de su área; 38 pruebas |
| T16 | Gonzalo | Registro de auditoría encadenado y exportación | Hecho. Cada evento guarda la huella del anterior; la verificación dice qué evento se ha cambiado o borrado; el Auditor exporta el registro a CSV firmado; 22 pruebas |
| T17 | Juan José | Ventanas Equipo y tareas, Mi turno e incidencia | Hecho. Ventanas 06, 07 y 08 según los mockups y la de alarmas con «Reconocer»; 39 pruebas |
| T18 | Itzel | Pruebas de integración y manual de usuario | Hecho. 8 flujos completos entre roles y el borrador del manual de usuario (`docs/Manual de usuario.md`); 9 pruebas |

**Cierre del Sprint 3 (26/11/2026):** las cuatro tareas en Done en el tablero, `develop` pasa a `main` y en `main` pasan las pruebas y se construye el `.exe`. Actas nº 08 a 12 firmadas, horas reales en el Product Backlog y capturas del tablero al inicio y al final.

**Sprint 4 · T19 y T20** (30/11 al 13/12). Cada tarea la suben dos personas sobre la misma rama.

| Tarea | Responsable | Qué es | Estado |
|---|---|---|---|
| T19 | Sergio (servidor) y Juan José (ventanas) | Auditor y Administrador | Hecha y fusionada en `develop` el 04/12/2026 (pull request #73). Servidor: aprobar y rechazar cuentas, crear y editar cuentas, vínculos Supervisor–Técnico, alta de sensores, edición de umbrales con justificación e historial, y el panel de cumplimiento del Auditor. Ventanas: usuarios, sensores, reautenticación, registro de auditoría y cumplimiento. 58 pruebas |
| T20 | Itzel (pruebas e instalación) y Gonzalo (memoria y guion) | Pruebas finales, instalación portable, memoria y guion de la defensa | Pull request #74 fusionada el 09/12. Itzel: 3 resoluciones, rendimiento, ejecutable, 9 fallos arreglados y manual completo, 24 pruebas (`docs/Resultados T20.md`). Gonzalo: memoria final y guion de la defensa, como documento aparte para Canvas (no van en el repositorio). Falta probar el `.exe` de `production` en un equipo donde nunca se haya instalado Python |

**Pruebas:** 696 en verde (144 del Sprint 1, 342 del Sprint 2, 108 del Sprint 3, 82 del Sprint 4, 5 de los sensores de entorno y seguridad y 15 del control de acceso).

**Lo que ya se ve en la aplicación:** acceso con segundo paso; para el **Supervisor**, el panel en directo, el histórico, «Equipo y tareas» y las alarmas; para el **Técnico**, «Mi turno», el registro de incidencias y su histórico de 7 días; para el **Auditor**, el panel de cumplimiento, el registro de auditoría (consultar, verificar y exportar) y el histórico de las 9 áreas; para el **Administrador**, la gestión de usuarios y vínculos, los sensores con sus umbrales y su propia actividad; y el **control de acceso** (cámara CAM-01 de la entrada y barrera) para la Supervisora de A9, el Administrador y, en solo lectura, el Auditor.

**Cierre del Sprint 4:** hecho por el Scrum Master, Sergio, con T19 y T20 fusionadas: actas nº 13 a 17, Product Backlog y lista de requisitos, capturas del tablero al inicio y al final, paso de `develop` a `main` y de `main` a `production` con el `.exe` nuevo.

---

## 2. Cómo se instala

AUREA Sentinel es una **aplicación totalmente local**: un único programa que funciona en el propio equipo, con su base de datos SQLite en un archivo. No usa servicios externos, ni la nube, ni conexión a internet, y no hay que instalar, contratar ni configurar ningún servidor. La parte que atiende las peticiones (`servidor/`) es un módulo interno del programa: solo responde al propio equipo (`127.0.0.1`) y se para al cerrar la aplicación.

**Para usarla (Windows):** descargar `AUREA Sentinel.exe` de la rama `production` del repositorio y abrirlo con doble clic. La primera vez crea su base de datos en `%APPDATA%\AUREA Sentinel\`, las 18 cuentas de demostración y **30 días de lecturas** de los 40 sensores (con el `.exe`, el primer arranque tarda unos 11 segundos y los siguientes unos 6; la base ocupa unos 33 MB). El `.exe` no está firmado digitalmente: Windows (SmartScreen o Defender) puede avisar la primera vez; hay que elegir «Más información → Ejecutar de todas formas». Lo construye GitHub Actions (`.github/workflows/exe.yml`) con Python 3.14. El `.exe` de `production` es el del Sprint 4, construido por GitHub Actions el 09/12/2026 a partir de `main`.

**Para desarrollar (Debian 13):** todo viene de `apt`, sin pip (Debian trae Python 3.13; el `.exe` se construye con 3.14, y el código funciona con ambas).

| Pieza | Paquete | Versión |
|---|---|---|
| Interfaz | `python3-pyside6.qtwidgets`, `python3-pyside6.qtsvg` | 6.8.2.1 |
| Módulo de datos interno | `python3-fastapi`, `python3-uvicorn` | 0.115.11 · 0.32.0 |
| Base de datos | `sqlite3` de Python (incluido) | 3.46 |
| Contraseñas | `python3-argon2` | 21.1.0 |
| Código QR del segundo factor | `python3-segno` | 1.6 o superior |
| Comunicación interna y pruebas | `python3-httpx`, `python3-pytest-cov` | 0.28.1 · 5.0.0 |
| Empaquetado (solo para el `.exe`) | `pyinstaller` (pip) | 6.x |

```
pkexec apt install -y python3-pyside6.qtwidgets python3-pyside6.qtsvg python3-fastapi \
  python3-uvicorn python3-argon2 python3-httpx python3-segno python3-pytest-cov
```

Con pip, en un entorno virtual: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.

### Base de datos

Un único archivo SQLite: `~/.local/share/AUREA Sentinel/aurea sentinel.db` en Linux y `%APPDATA%\AUREA Sentinel\aurea sentinel.db` en Windows (se cambia con la variable `AUREA_BD`). Se crea y se actualiza sola al abrir la aplicación con las migraciones de `servidor/migrations/` (001 esquema, 002 catálogo, 003 segundo factor y sensores de cada técnico, 004 administrador e historial de umbrales). Para empezar de cero basta con borrar el archivo.

### Cómo se construye el `.exe`

PyInstaller no genera ejecutables de Windows desde Linux, por eso lo hace GitHub Actions en un Windows de GitHub (a mano desde *Actions → Ejecutable de Windows → Run workflow*, o automáticamente al subir a `main`). En un Windows propio: `pip install -r requirements.txt pillow` y `pyinstaller aurea_sentinel.spec`; sale `dist/AUREA Sentinel.exe`. Antes de construir, GitHub Actions pasa las pruebas. El `.exe` del Sprint 2 se probó en Windows 11 el 17/11/2026: primer arranque (18 cuentas y 30 días de lecturas en unos 11 s), login del Técnico, segundo paso con el QR y una aplicación autenticadora y panel del Supervisor, permisos (un sensor de otra área da 403), lectura sin firma rechazada y `--simulador` con 108 lecturas firmadas en 3 ciclos.

---

## 3. Cómo se usa

**Abrir la aplicación.** Doble clic en `AUREA Sentinel.exe`. No hay nada que instalar ni configurar y no necesita internet ni red.

**Entrar.** En la pantalla de acceso se escribe el correo y la contraseña (el icono del ojo la muestra). «Equipo compartido» evita que se recuerde el correo. Si algo falla, el mensaje es siempre el mismo y tras 5 fallos seguidos la cuenta se bloquea 15 minutos.

**Segundo paso (Supervisor, Auditor y Administrador).** Tras acertar la contraseña aparece la ventana de verificación, con el nombre, el rol y el área de quien entra:
- **La primera vez** enseña un código QR (y la clave escrita en grupos de cuatro). Se escanea con una aplicación autenticadora del móvil (por ejemplo Google Authenticator, Microsoft Authenticator o Aegis), se escribe el primer código de 6 dígitos y se entra.
- **Los días siguientes** solo se escribe el código que enseña la aplicación. Se puede pegar entero.
- Hay 5 minutos para escribirlo y 3 intentos; con el tercer error se vuelve a pedir la contraseña. Un código ya usado no vale otra vez.
- El **Técnico** entra solo con la contraseña.

**Panel del Supervisor.** Al entrar, las tarjetas de los sensores de su área con valor, estado, tendencia y umbrales; cuatro indicadores; las alarmas (activas, de hoy o de 7 días) y su equipo de técnicos. Se actualiza solo cada 5 segundos. Pulsar una tarjeta abre el histórico de ese sensor.

**Histórico.** Se elige sensor y periodo (24 horas, 7 días, 30 días o fechas propias) y se puede comparar con otro sensor de la misma unidad. Muestra mínimo, máximo y media, la gráfica con los umbrales y la tabla paginada. «Exportar CSV» guarda los datos en un archivo que abre Excel y queda anotado en el registro de auditoría.

**Equipo y tareas (Supervisor, ventana 06).** La tabla de sus técnicos (sensores asignados, tareas abiertas, última actividad y si está disponible u ocupado), el tablero Pendiente · En curso · Hecha y el formulario «Nueva tarea», que solo ofrece sus técnicos y los sensores de su área. La prioridad se ve por el color del borde y por texto. Una tarea puede ir ligada a una alarma.

**Alarmas (Supervisor).** Las alarmas del área con el mismo filtro que el panel; las abiertas tienen el botón «Reconocer». Una alarma reconocida se cierra sola cuando el valor vuelve al rango.

**Mi turno (Técnico, ventana 07).** Una franja de aviso si uno de sus sensores entra en umbral, las tarjetas de sus sensores, «Mis tareas» (con Empezar, Terminar y Registrar), la gráfica de 7 días y las acciones rápidas. **Registrar incidencia (ventana 08)** es un diálogo con el sensor y la tarea ya elegidos, el tipo (inspección visual, lectura manual o anomalía), el valor medido comparado con el del sistema y su tolerancia (±1 % del rango) y las observaciones. Se valida en la ventana y otra vez en el servidor. El Técnico tiene también «Mis incidencias» y su «Histórico (7 días)».

**Cumplimiento y registro (Auditor).** El panel de cumplimiento enseña cinco indicadores de los últimos 30 días (cuentas con segundo factor, inicios de sesión fallidos, lecturas rechazadas, cambios de configuración e integridad del registro) y el porcentaje de lecturas válidas de cada área en las últimas 24 horas. «Registro de auditoría» lista los eventos con los nombres ocultos, con búsqueda y filtro por resultado; «Verificar de nuevo» comprueba la cadena y «Exportar CSV firmado» guarda el registro con su firma. Cada exportación queda anotada.

**Usuarios y sensores (Administrador).** «Usuarios» lista las solicitudes pendientes (Aprobar, o Rechazar con un motivo), los vínculos Supervisor–Técnico y las cuentas, que se pueden crear y editar (rol, área, supervisor, activa o bloqueada). Crear y editar una cuenta piden otra vez el código de 6 dígitos del Administrador. «Sensores» permite cambiar los umbrales de un sensor con un motivo de al menos 10 caracteres y el código de 6 dígitos, y dar de alta un sensor nuevo; cada cambio queda en el historial del sensor y en el registro de auditoría. «Mi actividad» enseña sus propios eventos.

**Control de acceso (Supervisora de A9, Administrador; Auditor en solo lectura).** Imagen de la cámara CAM-01 que apunta a la entrada de la central, con la garita, la barrera y los vehículos que llegan. Las flechas giran e inclinan la cámara y **+** / **−** hacen zoom; **Subir barrera** la levanta y baja sola a los 20 segundos (o con **Bajar barrera**). Si el sensor XT-905 detecta a alguien sin identificar, la imagen lo marca en rojo. Cada movimiento de la cámara y de la barrera queda en el registro de auditoría. La imagen es simulada: el proyecto no tiene una cámara física.

**Manual de usuario.** El manual por rol, con capturas, está en `docs/Manual de usuario.md`.

**Sesión.** Caduca sola (15 minutos Supervisor y Auditor, 30 Técnico, 10 Administrador) y vuelve a la pantalla de acceso; también se cierra con «Cerrar sesión».

**Pedir una cuenta.** En la pantalla de acceso, «Registrarse»: la cuenta queda **pendiente**, sin poder entrar, hasta que el Administrador la apruebe en «Usuarios».

**Cuentas de demostración** (correo `nombre.apellido@cn-valdecierzo.es`, sin tildes; contraseña de todas: `Valdecierzo-2026!`):

| Rol | Ejemplo |
|---|---|
| Supervisor (9, uno por área) | `laura.mendez@cn-valdecierzo.es` |
| Técnico (6, dependen de un supervisor) | `diego.paredes@cn-valdecierzo.es` |
| Auditor (2) | `beatriz.lara@cn-valdecierzo.es` |
| Administrador (1) | `alvaro.campos@cn-valdecierzo.es` |

Cada técnico tiene asignados sensores de su área: los cuatro de su supervisor si es el único, dos y dos si hay dos. La primera vez se crean también 3 tareas de ejemplo por técnico (una pendiente, una en curso y una hecha con su inspección). La contraseña de demostración es pública a propósito (la aplicación se entrega para que el profesor la abra sin preparar nada). Una instalación real no debe sembrar cuentas con una contraseña conocida.

**Generar lecturas de sensores.** Con la aplicación abierta: `AUREA Sentinel.exe --simulador` (acepta `--intervalo`, `--ciclos`, `--semilla` y `--sin-excursiones`). El simulador busca la aplicación en `servidor.json` (que ella escribe al abrirse y borra al cerrarse), firma cada envío y lo manda al servidor, que valida la firma, el rango físico y la fecha antes de guardar. Escribe una lectura de los 36 sensores cada 5 s. Dos lecturas del mismo sensor en el mismo segundo cuentan como repetidas, así que no tiene sentido un intervalo menor de 1 s. Con `--destino bd` escribe directamente en la base de datos, sin firma y sin necesitar la aplicación.

**Para desarrollar sin móvil.** `AUREA_DOBLE_FACTOR=no` desactiva el segundo factor y `AUREA_SIN_HISTORICO=1` evita cargar los 30 días. Por defecto, el segundo factor está **activado**. No se usan en la entrega.

---

## 4. Claves y secretos

**En el repositorio no hay ninguna clave ni contraseña.** Esto es lo que existe y dónde vive cada cosa:

| Qué | Dónde está | Notas |
|---|---|---|
| Acceso a la base de datos | Es un archivo local de la carpeta de datos del usuario; no hay usuario ni contraseña de base de datos | Lo protegen los permisos del sistema operativo sobre esa carpeta |
| Configuración | Variables de entorno o fichero `.env` | `.env` está en `.gitignore` y no se sube. La plantilla es `.env.example` (sin valores secretos) |
| Contraseña de las cuentas de demo | `Valdecierzo-2026!` (constante `PASSWORD_DEMO`), o la variable `AUREA_DEMO_PASSWORD` si se define | Es una contraseña de demostración conocida, solo para las cuentas ficticias de la central; no protege ningún dato real |
| Contraseñas de usuarios | En la base de datos solo como hash **Argon2id** | No se pueden recuperar, solo restablecer |
| Tokens de sesión | El cliente guarda el token **solo en memoria**. La base guarda su hash SHA-256 | Caducan según el rol |
| Secreto del segundo factor | Tabla `segundo_factor` de la base de datos local | Hace falta en claro para calcular el código, así que lo protege el sistema operativo igual que el resto de la base. Es un límite conocido: en una instalación con varios equipos se guardaría cifrado |
| Desafío entre contraseña y código | Tabla `desafio_2fa`: solo el hash del token, 5 minutos, 3 intentos | Mismo tratamiento que las sesiones |
| Clave de firma de lecturas | Variable `AUREA_CLAVE_INGESTA` o, si no existe, un archivo `clave_ingesta.key` que se crea al azar junto a la base de datos | Nunca está en el repositorio. El servidor y el simulador son del mismo equipo y comparten la carpeta, así que no hay nada que copiar |
| Clave de firma de los CSV de auditoría | Variable `AUREA_CLAVE_EXPORTACION` o, si no existe, un archivo `clave_exportacion.key` que se crea al azar junto a la base de datos | Distinta de la de las lecturas. Nunca está en el repositorio |
| Último correo usado | Ajustes locales de Qt (`~/.config/AUREA AUDIT/`) | Solo el correo, nunca la contraseña. Se omite con «Equipo compartido» |

Cifrado (TLS) solo haría falta si algún día los datos salen del equipo. Hoy todo es local: las ventanas y el módulo de datos están en el mismo programa y se hablan dentro del equipo (`127.0.0.1`, puerto libre elegido al arrancar), sin abrirse a la red.

---

## 5. Cómo está hecho

```
aurea-sentinel/
├── aurea_sentinel.py       punto de entrada del .exe (aplicación o --simulador)
├── aurea_sentinel.spec     receta de PyInstaller
├── requirements.txt · pytest.ini · .env.example   dependencias, configuración de las pruebas y plantilla de ajustes
├── servidor/               módulo de datos interno (el nombre de la carpeta es histórico)
│   ├── local.py            prepara la base de datos, carga el histórico, activa el módulo y anota su dirección
│   ├── db.py · migrate.py · config.py   conexión SQLite, migraciones y rutas
│   ├── api/                operaciones: login, segundo factor, registro, datos públicos, lecturas e histórico, alarmas,
│   │                       equipo, ingesta, permisos, tareas e incidencias (trabajo.py), registro de auditoría (registro.py),
│   │                       administración (administracion.py), panel de cumplimiento (cumplimiento.py) y
│   │                       control de acceso, cámara y barrera (control_acceso.py)
│   ├── migrations/         001_esquema · 002_catalogo (áreas, roles, 40 sensores) · 003_segundo_factor · 004_administrador (historial de umbrales) · 005_sensores_entorno (los 4 sensores nuevos en bases ya creadas) · 006_control_acceso (cámara y barrera)
│   ├── seguridad.py        Argon2id, tokens, política de contraseñas
│   ├── totp.py · qr.py · doble_factor.py   códigos de 6 dígitos, código QR y desafío
│   ├── ingesta.py · claves.py   firma, validación de lecturas, alarmas y claves de firma
│   ├── historico.py · descubrimiento.py     30 días de lecturas y el archivo servidor.json
│   ├── usuarios.py · sesiones.py   consultas a la base de datos
│   ├── auditoria.py        registro de eventos encadenado con huellas SHA-256 y su verificación
│   └── datos_demo.py       las 18 cuentas de demostración, el reparto de sensores y las tareas de ejemplo
├── simulador/              modelo del sensor, destinos de las lecturas (base de datos o API firmada), línea de comandos
├── cliente/                ventanas de la aplicación de escritorio (PySide6)
│   ├── modelo/             sesión, comunicación con el módulo de datos, formato de cifras y fechas, menús por rol
│   ├── vista/              acceso, login, registro, verificación, panel, histórico, equipo y tareas, Mi turno,
│   │                       incidencia, alarmas, usuarios, sensores del Administrador, reautenticación,
│   │                       registro de auditoría, cumplimiento, control de acceso (cámara simulada),
│   │                       gráficas, tarjetas y estilos
│   └── controlador/        acceso (con segundo paso), sesión abierta, Supervisor, Técnico, Auditor, Administrador,
│                           control de acceso y arranque
├── scripts/                PDF de las actas, diagramas UML, capturas del Kanban, resultados de T14 y copia de este documento
├── equipo/                 ficha de cada miembro (tarea asignada y usuario de GitHub)
├── tests/                  696 pruebas
├── docs/                   resultados de T14 y de T20 (con capturas en 3 resoluciones)
│                           y manual de usuario (con sus capturas)
├── DOCUMENTACION.md        este documento
└── .github/                plantillas de issue y de pull request, y el flujo que construye el .exe
```

**MVC.** El *modelo* guarda los datos y habla con el módulo de datos, la *vista* son las ventanas y el *controlador* las conecta. Ninguna ventana toca la base de datos: todo pasa por ese módulo. Las gráficas se dibujan con `QPainter`, sin librerías nuevas.

**Login y segundo factor.** El módulo de datos responde siempre con el mismo mensaje (no revela si el correo existe, si la contraseña falló o si la cuenta está bloqueada) y tarda lo mismo en cada caso. Para Supervisor, Auditor y Administrador, acertar la contraseña no abre sesión: abre un *desafío* de 5 minutos. El código TOTP (RFC 6238, implementación propia con HMAC-SHA1, 30 s, 6 dígitos y tolerancia de un intervalo) se comprueba en `/auth/2fa/activar` (la primera vez) o `/auth/2fa/verificar`. Cada error cuenta también para el bloqueo de la cuenta. Todo queda en `evento_auditoria`.

**Permisos.** `servidor/api/permisos.py` contiene la tabla del apartado 6.2 como datos y una dependencia `requiere(recurso, acción)`. En cada petición se comprueba primero el rol, después el área o el vínculo, y solo entonces se consultan datos. Los ámbitos son: `area` (Supervisor), `asignados` (Técnico), `agregados` (Auditor), `todo` (inventario y registro completo), `equipo` (lo de los técnicos del Supervisor) y `propias` (lo de la propia persona). Lo que no está en la tabla está prohibido, y la respuesta es siempre el mismo 403 y un evento `acceso_denegado`.

**Ingesta firmada.** `POST /ingesta/lecturas` recibe hasta 500 lecturas con dos cabeceras: `X-Aurea-Marca` (la hora del envío, a ±300 s de la del servidor) y `X-Aurea-Firma` (`HMAC-SHA256(clave, marca + "." + cuerpo)`). Cada lectura se valida por separado: sensor conocido y activo, valor dentro del rango físico del sensor (y finito), fecha ni del futuro ni de hace más de 31 días. Se guarda lo válido y se anota lo rechazado. Una lectura repetida no pisa a la original. Al guardar se calcula el estado de cada sensor y se abre, escala o cierra su alarma.

**Tareas e incidencias (T15).** `POST /tareas` comprueba que el técnico es del Supervisor y que el sensor (o la alarma) es de su área; `PATCH /tareas/{id}/estado` solo lo hace el técnico al que está asignada, y al pasar a «hecha» se guarda la fecha de cierre. `POST /incidencias` exige que el sensor esté asignado al técnico y, si hay tarea, que sea suya y del mismo sensor; una lectura manual necesita un valor dentro del rango físico. La respuesta incluye el último valor del sistema y la diferencia. `POST /alarmas/{id}/reconocer` solo vale para alarmas abiertas del área del Supervisor. Todo queda en `evento_auditoria`.

**Registro encadenado (T16).** Cada evento guarda `hash_anterior` y `hash` = SHA-256 de la huella anterior y de su contenido (instante, actor, acción, recurso, resultado y detalle). Antes de leer la última huella se reserva la escritura (`BEGIN IMMEDIATE`), así que dos peticiones a la vez no pueden enlazar con el mismo evento. `verificar` recorre el registro y dice el primer evento roto: cambiado, borrado o colado sin huella. La exportación es un CSV con una cabecera (fecha, número de eventos, estado de la cadena y última huella) y, en la última línea, su firma HMAC-SHA256; `POST /auditoria/comprobar-firma` comprueba que nadie lo ha tocado. Los eventos anteriores al Sprint 3, sin huella, se cuentan aparte.

**Administrador y cumplimiento (T19).** Las operaciones que cambian identidades o umbrales (`POST /admin/cuentas`, `PATCH /admin/cuentas/{id}`, `POST /admin/sensores` y `PATCH /admin/sensores/{tag}/umbrales`) piden en el cuerpo el código TOTP de la propia sesión (`codigo_mfa`): `doble_factor.verificar_directo` lo comprueba sin crear un desafío nuevo y el intento, bueno o malo, queda en el registro (`reautenticacion_mfa` o `reautenticacion_fallida`). Cada cambio de umbral guarda en `historial_umbral` los valores de antes y de después, quién lo hizo y una justificación de al menos 10 caracteres. `GET /admin/solicitudes`, `POST /admin/cuentas/{id}/aprobar` y `/rechazar` gestionan las cuentas pendientes. `GET /cumplimiento/resumen` da al Auditor la cobertura del segundo factor, los inicios de sesión fallidos, los bloqueos, las lecturas rechazadas, los cambios de configuración, la integridad del registro y la disponibilidad del dato por área, siempre agregados.

**Datos de prueba.** `servidor/historico.py` genera 30 días de lecturas (una cada 5 minutos, unas 311.000 filas) con el mismo modelo que el simulador y una semilla fija, así que sale siempre igual.

**Registro.** La cuenta se guarda como «pendiente». Los técnicos eligen su supervisor y heredan su área (lo comprueba la propia base de datos). Si el correo ya existe, la respuesta es igual que si no existiera.

**Ventanas.** Copian los mockups: azul `#0B2D5B`, tarjetas blancas, menú lateral con pie de usuario, avatar con insignia de rol, barra de estado azul. Por debajo de 1366 px el menú queda de iconos (68 px) y se oculta el indicador de estado de la cabecera.

**Diferencias con los mockups** (a propósito, para no mostrar cosas que no corresponden):
- La cabecera dice «Servidor conectado» en vez de «Datos en vivo». Los datos en vivo existen en el panel del Supervisor, pero el rótulo de la cabecera no se ha cambiado.
- El pie del menú no dice «MFA verificado»: la verificación existe, pero el pie no lo muestra.
- El menú del Supervisor tiene «Informes del área», como en el mockup, pero esa sección no tiene ventana propia: ninguna tarea del backlog la cubría y, al abrirla, sale un aviso de que estaba prevista para el Sprint 4. Los datos del área se exportan desde el histórico con «Exportar CSV».
- La barra de estado no muestra «TLS 1.3»: todo es local y no sale del equipo.
- El diálogo de incidencia (mockup 08) no adjunta ficheros (certificado o foto): el servidor no guarda ficheros. La referencia del certificado se escribe en las observaciones.
- El logo es el oficial de AUREA AUDIT, sacado del PDF de imagen corporativa entregado en Canvas (`cliente/recursos/aurea_isotipo.png`, solo la «A»). Es una imagen de 590×475 px: se ve nítida en los paneles de acceso, pero convendría tener el original en vector.
- La fuente es Aptos si está instalada y, si no, Segoe UI o Noto Sans.
- El formulario de registro lista los supervisores del área antes de iniciar sesión, como en el mockup. Eso enseña nombres de personal a quien aún no se ha identificado; si el CTO lo considera un riesgo, se cambia por escribir el correo del supervisor.

---

## 6. T09 · Análisis de amenazas y tabla de permisos

### 6.1 Qué puede salir mal y qué hacemos

| Parte | Qué podría pasar | Qué hacemos | Estado |
|---|---|---|---|
| **Cliente** | Alguien roba la contraseña mirando la pantalla o con un programa que registra teclas | Contraseña oculta, con botón para verla; no se guarda en disco. Aun con la contraseña, hace falta el código del móvil | Hecho |
| | Alguien usa un equipo que otra persona dejó abierto | Sesión con caducidad por rol y botón «Cerrar sesión»; al caducar vuelve al login | Hecho |
| | Alguien manipula el cliente para ver otra área | El cliente solo esconde menús; **el módulo de datos decide** qué se devuelve (40 intentos probados en T14) | Hecho para lecturas, histórico, alarmas, equipo, inventario, tareas, incidencias y registro de auditoría |
| **Módulo de datos** | Adivinar contraseñas probando muchas | Bloqueo de 15 min tras 5 fallos; contraseña mínima de 12 caracteres y lista de contraseñas filtradas | Hecho |
| | Descubrir qué correos existen | Mismo mensaje y mismo tiempo de respuesta con cualquier fallo; el registro responde igual si el correo ya existe | Hecho |
| | Robar un token de sesión | Token aleatorio de 256 bits, solo su hash en la base de datos, caducidad, se invalida al cerrar sesión o al bloquear la cuenta | Hecho |
| | Enviar datos mal formados o enormes | Validación de todos los campos con límites de longitud; las contraseñas largas se limitan a 256 caracteres; un envío de lecturas admite como máximo 500 | Hecho |
| | Espiar la comunicación entre las ventanas y el módulo de datos | Es interna del equipo (`127.0.0.1`), sin red; TLS solo si algún día sale | No aplica hoy |
| | Saltarse el segundo factor | Código de 6 dígitos obligatorio para Supervisor, Auditor y Administrador; el desafío caduca a los 5 minutos y se cierra con 3 errores; un código no vale dos veces | Hecho (Sprint 2, T11) |
| **Base de datos** | Que alguien con acceso edite o borre el rastro de lo que hizo | El registro de auditoría no admite `UPDATE` ni `DELETE` (lo impide la propia base) | Hecho. Además, cadena de huellas: si se cambia o se borra un evento, la verificación dice cuál (Sprint 3, T16) |
| | Datos incoherentes (técnico sin supervisor, umbrales al revés, lecturas duplicadas, sensores de otra área asignados a un técnico) | Claves, restricciones y disparadores en las tablas | Hecho |
| | Robo de contraseñas si se filtra la base | Solo hashes Argon2id | Hecho |
| | Que un técnico registre trabajo sobre sensores o tareas que no son suyos | El servidor exige que el sensor esté asignado al técnico y que la tarea sea suya y del mismo sensor | Hecho (Sprint 3, T15) |
| **Simulador** | Que alguien envíe lecturas falsas haciéndose pasar por él | Firma HMAC de cada envío con marca de tiempo, rango físico válido y fecha razonable; 30 intentos probados en T14 | Hecho (Sprint 2, T12) |

### 6.2 Qué puede hacer cada rol (implementado hasta donde dice la última columna)

«Su área» = el área del supervisor. «Sus sensores» = los que le asigna su supervisor. Todo lo que no está aquí está prohibido.

| Recurso | Acción | Supervisor | Técnico | Auditor | Administrador | Estado |
|---|---|---|---|---|---|---|
| Lecturas en directo | Ver | Su área | Sus sensores | Solo agregados | — | Hecho (T11) |
| Histórico de sensores | Ver | 30 días, su área | 7 días, sus sensores | Agregados | — | Hecho (T11) |
| | Exportar CSV | Sí (queda en el registro) | — | — | — | Hecho (T11) |
| Alarmas | Ver | Su área | De sus sensores | Solo en informes | — | Hecho (T11) |
| | Reconocer | Sí | — | — | — | Hecho (T15) |
| Tareas | Crear y asignar | A sus técnicos | — | — | — | Hecho (T15) |
| | Ver | Las de su equipo | Las suyas | — | — | Hecho (T15) |
| | Cambiar estado | — | Las suyas | — | — | Hecho (T15) |
| Incidencias | Crear | — | Sobre sus sensores | — | — | Hecho (T15) |
| | Ver | Las de su equipo | Las suyas | Solo lectura, sin nombres | — | Hecho (T15) |
| Cuentas | Solicitar | Cualquiera, sin sesión | | | | Hecho (Sprint 1) |
| | Aprobar, rechazar | — | — | — | Sí | Hecho (T19) |
| | Crear, editar y bloquear | — | — | — | Sí, con código de 6 dígitos | Hecho (T19) |
| Vínculos supervisor → técnico | Ver | — | — | — | Sí | Hecho (T19) |
| | Asignar | — | — | — | Sí, al aprobar o editar una cuenta | Hecho (T19) |
| Sensores y umbrales | Ver inventario | — | — | Solo lectura | Sí | Hecho (T11) |
| | Alta de sensor | — | — | — | Sí, con motivo y código de 6 dígitos | Hecho (T19) |
| | Editar umbral | — | — | — | Sí, con motivo y código de 6 dígitos | Hecho (T19) |
| Panel de cumplimiento | Ver | — | — | Sí, solo agregados | — | Hecho (T19) |
| Equipo | Ver técnicos del supervisor | Su equipo | — | — | — | Hecho (T11) |
| Registro de auditoría | Ver | — | — | Todo, con nombres ocultos | Solo sus propios eventos | Hecho (servidor T16, ventanas T19) |
| Control de acceso (cámara CAM-01 y barrera) | Ver | Solo el de A9 | — | Sí, con nombres ocultos | Sí | Hecho |
| | Mover la cámara, subir y bajar la barrera | Solo el de A9 | — | — | Sí | Hecho |
| | Verificar y exportar | — | — | Sí (CSV firmado) | — | Hecho (servidor T16, ventanas T19) |

Regla general: en cada petición el módulo de datos comprueba **rol**, luego **área o vínculo**, y solo entonces consulta datos. Si algo no coincide responde «prohibido» y lo anota en el registro.

---

## 7. Pruebas

**696 pruebas en verde** (676 al cerrar T20 el 04/12/2026; 5 con los sensores de entorno y 15 con el control de acceso el 14/12/2026). **Cobertura del 94 %** en `servidor`, `simulador`, `cliente/modelo` y `cliente/controlador`, medida el 25/11/2026 sobre `develop` con el Sprint 3 y con las pruebas repartidas en procesos como en GitHub Actions; no se ha vuelto a medir con el código del Sprint 4. El requisito RNF-08 pide al menos el 70 %.

| Archivo | Pruebas | Qué comprueba |
|---|---|---|
| `test_bd.py` | 18 | 9 áreas, 4 roles, 40 sensores; claves y restricciones; el registro de auditoría no se edita |
| `test_auth.py` | 22 | Login correcto e incorrecto, mensaje idéntico con correo inexistente, bloqueo a los 5 intentos y fin del bloqueo, cuentas pendientes, caducidad por rol, cierre de sesión, token no guardado en claro |
| `test_registro.py` | 12 | Cuenta pendiente, reglas por rol, contraseñas débiles, correo repetido, datos públicos del formulario |
| `test_seguridad.py` | 6 | Argon2id, tokens, política de contraseñas |
| `test_simulador.py` | 15 | Rangos físicos, valores en torno al nominal, excursiones, repetibilidad con semilla, 40 sensores en la base |
| `test_datos_demo.py` | 6 | Las cuentas de demo cumplen lo que pide el enunciado (9 principales, 6 relacionados, alguno con varios) |
| `test_local.py` | 5 | El módulo interno, el puerto libre y la siembra de cuentas de la primera vez |
| `test_cliente_modelo.py` | 10 | Datos de sesión y comunicación con el módulo de datos real y con uno caído |
| `test_cliente_controlador.py` | 27 | Login, registro y caducidad, con un módulo de datos simulado; flujo completo de la aplicación |
| `test_vistas.py` | 23 | Nombre y rol visibles en las 4 vistas del Sprint 1, menú por rol, cambio de tamaño, tamaño mínimo 1024×640 |
| **T11** `test_totp.py` | 25 | Códigos con los vectores oficiales de la RFC 4226, ventana de tiempo, secretos y QR |
| `test_segundo_factor.py` | 25 | Desafío, primera configuración, código bueno y malo, reutilización, bloqueo, caducidad, auditoría |
| `test_permisos.py` | 34 | La tabla de permisos rol por rol y que lo denegado se anota |
| `test_datos_api.py` | 39 | Endpoints de datos, filtrado por área y técnico, CSV, límites de días |
| `test_asignacion_sensores.py` | 5 | Tabla de sensores por técnico, su disparador y el reparto de la demo |
| **T12** `test_ingesta.py` | 27 | Firma, marca de tiempo, rangos, fechas, duplicados, alarmas, auditoría |
| `test_historico.py` | 10 | 30 días de datos, repetibilidad, carga la primera vez, `servidor.json` |
| `test_simulador_firmado.py` | 12 | El simulador firma, encuentra la aplicación, sigue si cae y se rinde tras 5 fallos |
| **T13** `test_vistas_sprint2.py` | 57 | Casillas del código, ventana 03, gráficas, tarjetas, panel, histórico, paginación |
| `test_acceso_2fa.py` | 13 | Acceso completo con segundo factor contra el servidor real |
| `test_controlador_supervisor.py` | 21 | Refresco del panel, errores, exportación a CSV |
| **T14** `test_permisos_por_area.py` | 43 | 40 intentos de ver datos de otra área o de otro rol y 3 comprobaciones generales |
| `test_lecturas_falsas.py` | 31 | 30 intentos de colar lecturas falsas y el recuento |
| `test_sensores_entorno.py` | 5 | Humedad exterior, calidad del aire, detección de llama y cámara de acceso: catálogo y umbrales, alarma por llama o intrusión, histórico en rango, bases antiguas que los reciben al abrir, asignación al técnico del área |
| `test_control_acceso.py` | 15 | La Supervisora de A9 sube y baja la barrera y mueve la cámara, todo en el registro; la barrera baja sola; topes de la cámara; el Auditor ve con nombres ocultos y no opera; el Administrador opera; otros supervisores y técnicos reciben 403; la intrusión de XT-905 llega a la imagen; menú por persona; la imagen para el coche ante la barrera bajada; ventana con mandos y en solo lectura |
| **T15** `test_trabajo.py` | 38 | Crear, ver y mover tareas; incidencias y lecturas manuales; reconocer alarmas; permisos de cada rol; tareas de ejemplo |
| **T16** `test_auditoria_cadena.py` | 22 | Enlace entre eventos, detección de cambios y borrados, escrituras a la vez, consulta sin nombres, CSV firmado y su comprobación |
| **T17** `test_vistas_sprint3.py` | 26 | Ventanas 06, 07 y 08, alarmas e incidencias con datos de ejemplo |
| `test_controlador_tecnico.py` | 13 | Las ventanas del Sprint 3 contra el servidor real: asignar, reconocer, mover tareas y registrar |
| **T18** `test_integracion.py` | 9 | 8 flujos completos entre roles (cada uno termina con el registro íntegro) y el manual de usuario |
| **T19** `test_administracion.py` | 38 | Cuentas pendientes, alta y edición, vínculos, alta de sensores, umbrales con historial, reautenticación y permisos del Administrador |
| `test_cumplimiento.py` | 8 | Los indicadores del panel de cumplimiento, la disponibilidad de las 9 áreas y que solo entra el Auditor |
| `test_controlador_administrador.py` | 8 | Las ventanas de usuarios y sensores contra el servidor real |
| `test_controlador_auditor.py` | 4 | Las ventanas de cumplimiento y registro contra el servidor real |
| **T20** `test_vistas_sprint4.py` | 23 | Los arreglos de las pruebas en 3 resoluciones y con los 4 roles |
| `test_rendimiento.py` | 1 | El histórico de 30 días de un sensor responde en menos de 2 s |

Las pruebas **nunca tocan los datos del usuario**: usan una base SQLite temporal (`AUREA_BD` apunta a una carpeta temporal) que se recrea desde cero antes de cada prueba, y no cargan los 30 días de histórico (`AUREA_SIN_HISTORICO`). El resultado de cada caso de T14 está en `docs/Resultados T14.md`.

---

## 8. Prueba de extremo a extremo

Con el módulo de datos real, una base de datos nueva y el simulador firmado como proceso aparte:
- Primer arranque: crea las cuentas y carga 30 días de lecturas en unos 4,3 s (311.076 lecturas, 372 alarmas, 16 sensores asignados a técnicos) y publica `servidor.json`; al parar, lo retira.
- 3 ciclos del simulador firmado (36 sensores, 1 s de intervalo): 108 lecturas nuevas.
- Técnico (Diego): entra solo con la contraseña. Histórico de 7 días de un sensor suyo: 0,03 s.
- Supervisor (Laura): el login responde que falta el código; se configura el segundo factor, un código malo da 401 («Te quedan 2 intentos»), uno bueno abre la sesión; ve los 4 sensores de su área; pedir un sensor de otra área da 403; exporta un CSV.

**Flujos entre roles (Sprint 3, T18):** el Supervisor asigna, el Técnico registra y el Supervisor lo ve; una alarma se abre, se reconoce, se atiende y se cierra sola; nadie se sale de lo suyo; el Auditor verifica y exporta; entrada con segundo factor; desde el cliente de escritorio; sesión caducada; y una jornada con mucha actividad a la vez.

**Pruebas finales (Sprint 4, T20, 04/12/2026):** los cuatro roles en 1280×720, 1920×1080 y 2560×1440 (con la escala de Windows al 150 % en la mayor), el histórico de 30 días de un sensor en 0,05 a 0,09 s con las 311.076 lecturas de la base de demostración, y el ejecutable en una carpeta vacía y sin Python en el entorno: arranca en 11,5 s la primera vez y 5,8 s las siguientes, el Técnico entra y recibe sus datos, los otros tres roles llegan al segundo factor, el simulador envía lecturas firmadas y al cerrar no queda ningún proceso abierto. Se encontraron y arreglaron 9 fallos (por ejemplo, editar una cuenta cambiaba el rol a Supervisor, y con la ventana por debajo de 1366 px no se podía cerrar sesión). El detalle y las capturas están en `docs/Resultados T20.md`.

**Prueba con el `.exe` en Windows (17/11/2026):** las ventanas se abrieron en una pantalla real; el Técnico entra solo con la contraseña y ve su sesión con nombre, rol, área y supervisor, y la Supervisora escanea el QR con una aplicación autenticadora, entra con el código y ve su panel.

---

## 9. Qué falta

**Hecho en el Sprint 3:**
1. T15 a T18 fusionadas en `develop` el 25/11, en el orden previsto y antes de sus fechas límite (pull request #65, #68, #66 y #64). 594 pruebas en verde.
2. Tablero con T01 a T18 en Done y capturas de inicio y de final del sprint.
3. `develop` en `main`, con las pruebas y el `.exe` construidos por GitHub Actions.
4. Product Backlog con el Sprint Backlog del Sprint 3, las horas reales y la lista de requisitos al día: RF-06, RF-07, RF-08 y RF-09 pasan a cumplidos.
5. Actas nº 08 (planificación, 20/11), 09 (sesión de trabajo, 24/11), 10 (seguimiento, 24/11), 11 (revisión y retrospectiva, 25/11) y 12 (cierre y entrega, 26/11), firmadas por los cuatro.

**Hecho en el Sprint 4 (30/11 al 13/12):**
1. T19 (Auditor y Administrador) fusionada en `develop` el 04/12 (pull request #73).
2. Pruebas finales de T20: 3 resoluciones con los 4 roles, rendimiento del histórico y ejecutable en una carpeta vacía, con 9 fallos arreglados (pull request #74, fusionada el 09/12). 676 pruebas en verde. `develop` a `main` (pull request #75) y `main` a `production` (pull request #76) hechas el 09/12.
3. Manual de usuario completo, con el Auditor y el Administrador (`docs/Manual de usuario.md`).
4. Memoria final y guion de la defensa, como documento aparte para Canvas (no van en el repositorio), y esta documentación al día.

**Hecho al cierre (11-13/12):**
5. Tarjetas de T19 y T20 movidas a Done en el tablero (20/20). Capturas del Kanban: la de inicio (la del 30/11 no se hizo a tiempo, así que se reconstruyó el 11/12 con el historial de estados y queda indicado que se generó después) y la final, también en vista de tabla para ver las 20 tareas a la vez.
6. Actas nº 13 a 17 del Sprint 4, firmadas por los cuatro.
7. Product Backlog con el Sprint Backlog del Sprint 4, las horas reales de cada persona y lista de requisitos actualizados: los 20 requisitos (12 RF y 8 RNF) quedan cumplidos.

**Corrección posterior a la entrega (14/12/2026):**
8. Faltaban 4 de los sensores acordados por el equipo: humedad exterior, calidad del aire, detección de llama y cámara de acceso. Se añaden al catálogo (40 sensores) con sus umbrales: `MT-805` Humedad exterior y `AT-806` Calidad del aire en la sala de control (CO₂) en A8, `BT-705` Detección de llama en la sala del diésel en A7 y `XT-905` Cámara de acceso principal (personas no identificadas por minuto) en A9. Una base de datos ya creada los recibe al abrir la aplicación (migración 005), con sus 30 días de histórico y asignados a los técnicos del área.
9. Control de acceso: la cámara de acceso no era solo un número. Ventana nueva con la imagen de la cámara CAM-01 de la entrada, mando de la cámara (giro, inclinación y zoom) y barrera, con permisos por rol y todo en el registro de auditoría (migración 006).

**Pendiente fuera del backlog:**
- Probar el `.exe` de `production` en un equipo o máquina virtual donde nunca se haya instalado Python.
- La autoevaluación por pares, que sube cada persona a Canvas.
- Cada persona rellena su apartado del guion de la defensa.

**Observación abierta de T14:** con una firma válida, la ingesta acepta un valor `true` o un número escrito como texto; se corrige declarando el campo como número estricto.

---

## 10. GitHub, tablero y acta

**Repositorio:** público, `JUANJOIC005/aurea-sentinel`. Ramas: `main` (versión entregada), `develop` (integración), `production` y una rama `tarea/Txx` por tarea. Cada tarea entra en `develop` con una pull request que cierra su issue; el Sprint 1 pasó a `main` con la pull request #32 (etiqueta `v0.1.0`). Las tareas del Sprint 2 entraron en `develop` el 12/11 en este orden: T11 (pull request #52), T12 (#53), T13 (#54) y T14 (#55). Las del Sprint 3, el 25/11: T15 (#65), T16 (#68), T17 (#66) y T18 (#64). Las del Sprint 4: T19 (#73, el 04/12) y T20 (#74, el 09/12); `develop` pasó a `main` con la #75 y a `production` con la #76, ambas el 09/12.

**Rama `production`:** contiene el código y el ejecutable ya compilado, `AUREA Sentinel.exe`, para abrirlo sin compilar. La rama `main` es la de pruebas y compilación: al subir a `main`, GitHub Actions pasa las pruebas y construye el `.exe`.

**Scrum Master y entrega:** el Scrum Master cambia en cada sprint: Juan José Ibáñez en el Sprint 1, Gonzalo Revuelta en el Sprint 2, Itzel Fajardo en el Sprint 3 y Sergio García en el Sprint 4 (acordado en el acta nº 12). El Scrum Master del sprint revisa y fusiona las pull request en `develop` y en `main`, lleva el tablero y las actas y entrega el proyecto al profesor. Sergio García es el Product Owner.

**Issues #1 a #20:** una por tarea del backlog (T01 a T20), con su hito (Sprint 1 a 4, con fecha de fin), prioridad y responsable como etiquetas, y el texto de la tarea con su criterio de «hecho».

**Protección de `main`:** GitHub no la permite en repositorios privados con cuenta gratuita; el repositorio es público y la norma es que solo el Scrum Master del sprint fusiona en `main`.

**Tablero Kanban:** https://github.com/users/JUANJOIC005/projects/1, con las 20 issues. Desde el 12/11/2026 sus columnas son las que pide la rúbrica: *Sprint Backlog · To Do · Doing · Done* (antes eran Por hacer · En curso · En revisión · Hecho). La captura de inicio del Sprint 2 se reconstruyó ese día con el historial de cambios de estado del tablero, porque no se hizo el 02/11, y la propia imagen lo indica. Hasta el Sprint 3 las capturas se generaban con `python3 scripts/kanban_captura.py <salida.png> "texto"`, que dibuja el tablero real (código, título, responsable, horas y prioridad de cada tarea, totales por columna y fecha y hora de la captura). Desde el Sprint 4 son capturas de pantalla del propio tablero en GitHub.

**Actas:** se hacen con la plantilla de actas de AUREA AUDIT (`scripts/actas_pdf.py` genera las del Sprint 1). Las del Sprint 2 son la nº 04 a la 07, las del Sprint 3, la nº 08 a la 12, y las del Sprint 4, la nº 13 a la 17, redactadas por el Scrum Master de cada sprint con la fecha, la hora, el lugar, los asistentes y los acuerdos de cada reunión, y firmadas por los cuatro.

**Product Backlog y lista de requisitos:** el Product Backlog (Excel, con la plantilla del profesor) y la lista de requisitos (PDF) se actualizan al cierre de cada sprint y se entregan con el resto: el Excel lleva una hoja de Sprint Backlog por sprint, las horas reales y la hoja de requisitos, y la lista de requisitos va también en PDF.

**Entregables de cada sprint en Canvas** («SPRINT N - DESARROLLO»; el del Sprint 4, hasta el 13 de diciembre a las 23:59): todas las actas de reunión del sprint en PDF; dos capturas del tablero Kanban (estado de todas las tareas al inicio y al final del sprint); enlace a GitHub con la rama principal actualizada y funcionando; copia del proyecto en `.zip` de la última versión funcional; y esta documentación actualizada al final del sprint. Además, cada miembro sube su Excel a la tarea de evaluación entre pares (si falta uno, el equipo entero tiene un 0 en esa parte). La rúbrica puntúa también que el Product Backlog y la lista de requisitos estén actualizados y concuerden con el proyecto, por eso se entregan con el resto.
