# Guion de la defensa · AUREA Sentinel

Cada persona rellena **lo que va a decir de verdad** en su apartado. Lo que está escrito aquí son datos del repositorio para apoyarse (qué tareas hizo, en qué pull request y dónde está el código); no es lo que cada uno debe decir.

**Duración total:** la que indique el profesor. Se reparte a partes iguales entre los cuatro y se anota aquí cuando se sepa: _[por rellenar]_.

**Orden de intervención:** _[por rellenar entre los cuatro]_

---

## Sergio García · Product Owner, Scrum Master del Sprint 4

- **Tareas:** T02 esqueleto MVC (#22) · T04 login con Argon2id (#23) · T05 registro pendiente (#24) · T11 permisos por rol y doble factor (#52) · T15 tareas, incidencias y alarmas (#65) · T19 servidor de Auditor y Administrador (#73).
- **Dónde está el código:** `servidor/api/auth.py`, `servidor/seguridad.py`, `servidor/api/permisos.py`, `servidor/totp.py`, `servidor/api/trabajo.py`, `servidor/api/administracion.py`, `servidor/api/cumplimiento.py`.
- **Su rol en el equipo y por qué:** _[rellena Sergio]_
- **Qué va a explicar en la defensa:** _[rellena Sergio]_

## Gonzalo Revuelta · Scrum Master del Sprint 2

- **Tareas:** T03 base de datos SQLite, migraciones y catálogo de 36 sensores (#26) · T06 simulador de sensores (#31) · T12 lecturas firmadas y 30 días de datos (#53) · T16 registro de auditoría encadenado y exportación (#68) · T20 memoria final y guion de la defensa.
- **Dónde está el código y los documentos:** `servidor/migrations/`, `simulador/`, `servidor/api/ingesta.py`, `servidor/historico.py`, `servidor/auditoria.py`, `servidor/api/registro.py`, `docs/Memoria final.md`.
- **Su rol en el equipo y por qué:** _[rellena Gonzalo]_
- **Qué va a explicar en la defensa:** _[rellena Gonzalo]_

## Juan José Ibáñez · Scrum Master del Sprint 1

- **Tareas:** T07 ventana base (#28) · T08 ventanas de login y registro (#30) · T13 doble factor, panel del Supervisor e histórico (#54) · T17 ventanas Equipo y tareas, Mi turno e incidencia (#66) · T19 ventanas de Auditor y Administrador (#73).
- **Dónde está el código:** `cliente/vista/`, `cliente/controlador/`, en particular `panel.py`, `historico.py`, `equipo.py`, `turno.py`, `usuarios.py`, `sensores_admin.py`, `registro_auditoria.py` y `cumplimiento.py`.
- **Su rol en el equipo y por qué:** _[rellena Juan José]_
- **Qué va a explicar en la defensa:** _[rellena Juan José]_

## Itzel Fajardo · Scrum Master del Sprint 3

- **Tareas:** T01 arranque local, flujo del ejecutable y scripts (#25) · T09 análisis de amenazas y tabla de permisos (#27) · T10 pruebas de login y registro (#29) · T14 pruebas de permisos y de lecturas falsas (#55) · T18 pruebas de integración y manual de usuario (#64) · T20 pruebas finales e instalación portable (#74).
- **Dónde está el código y los documentos:** `tests/`, `docs/Resultados T14.md`, `docs/Resultados T20.md`, `docs/Manual de usuario.md`, `.github/workflows/`.
- **Su rol en el equipo y por qué:** _[rellena Itzel]_
- **Qué va a explicar en la defensa:** _[rellena Itzel]_

---

## Demostración en vivo

- **Quién la hace:** _[por rellenar]_
- **Orden de los roles:** Supervisor → Técnico → Auditor → Administrador.
- **Pantallas de cada uno** (según el manual de usuario, `docs/Manual de usuario.md`):
  - Supervisor: panel, histórico, equipo y tareas, alarmas.
  - Técnico: Mi turno, registrar incidencia, histórico de 7 días.
  - Auditor: panel de cumplimiento y registro de auditoría (consultar, verificar, exportar).
  - Administrador: usuarios y sensores, con la reautenticación por código.
- **Antes de empezar:** abrir el `.exe` de la rama `production`; el segundo factor pide una aplicación autenticadora en el móvil para Supervisor, Auditor y Administrador. Las cuentas de demostración están en `DOCUMENTACION.md`.

## Preguntas esperadas

Quién responde cada una se rellena entre los cuatro. Entre paréntesis, dónde está la respuesta documentada.

| Pregunta | Quién responde | Dónde está la respuesta |
|---|---|---|
| ¿Por qué SQLite y no un servidor de base de datos? | _[por rellenar]_ | Es una aplicación local, sin servidor que instalar (`DOCUMENTACION.md`, apartado 2) |
| ¿Por qué no hay TLS? | _[por rellenar]_ | Todo va por `127.0.0.1`, dentro del equipo (apartado 4) |
| ¿Cómo sabéis que el registro de auditoría no se ha manipulado? | _[por rellenar]_ | Cadena de huellas SHA-256 y verificación (T16, apartado 5) |
| ¿Qué impide que un Supervisor vea datos de otra área? | _[por rellenar]_ | Tabla de permisos comprobada en el servidor, 40 intentos probados en T14 (apartado 6) |
| ¿Cómo se evita que alguien envíe lecturas falsas? | _[por rellenar]_ | Firma HMAC con marca de tiempo, rango físico y fecha razonable (T12, T14) |
| ¿Por qué el Administrador repite el código para editar? | _[por rellenar]_ | Reautenticación en operaciones sensibles (T19, `docs/Memoria final.md`, apartado 4) |
| ¿Por qué el Scrum Master rota en cada sprint? | _[por rellenar]_ | `docs/Memoria final.md`, apartado 7 |
| ¿Qué falta o qué haríais con más tiempo? | _[por rellenar]_ | `docs/Memoria final.md`, apartado 7, «Lo que queda por hacer» |
| ¿Funciona en otra pantalla u ordenador? | _[por rellenar]_ | Probado a 1280×720, 1920×1080 y 2560×1440 (`docs/Resultados T20.md`); falta probar el `.exe` en un equipo sin Python |
