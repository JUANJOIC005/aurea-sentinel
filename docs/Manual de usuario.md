# AUREA Sentinel · Manual de usuario

Explica, rol por rol, lo que se puede hacer en la aplicación.

---

## 1. Antes de empezar

**Qué es.** AUREA Sentinel supervisa los 40 sensores de la Central Nuclear Valdecierzo (ficticia), repartidos en 9 áreas. Cada persona ve solo lo que le corresponde según su rol y su área.

**Cómo se abre.** Doble clic en `AUREA Sentinel.exe`. No hay que instalar nada ni hace falta internet. La primera vez tarda unos segundos: prepara la base de datos con las cuentas de demostración, 30 días de lecturas y algunas tareas de ejemplo. Si Windows avisa («Windows protegió su PC»), pulsa **Más información → Ejecutar de todas formas**.

**Cuentas de demostración.** Correo `nombre.apellido@cn-valdecierzo.es` (sin tildes). Contraseña de todas: `Valdecierzo-2026!`

| Rol | Ejemplo | Qué ve |
|---|---|---|
| Supervisor | `laura.mendez@cn-valdecierzo.es` (área A1) | Su área, su equipo y sus tareas |
| Técnico | `diego.paredes@cn-valdecierzo.es` (depende de Laura) | Solo los sensores que le han asignado y sus tareas |
| Auditor | `beatriz.lara@cn-valdecierzo.es` | Datos agregados y el registro de auditoría |
| Administrador | `alvaro.campos@cn-valdecierzo.es` | Cuentas, sensores y umbrales |

**En todas las ventanas** se ve arriba a la derecha **quién eres y tu rol**, y abajo, en la barra azul, tu usuario, tu área y cuánto falta para que caduque la sesión.

---

## 2. Entrar en la aplicación

1. Escribe tu **correo** y tu **contraseña** y pulsa **Iniciar sesión**. El icono del ojo enseña la contraseña. Marca **Equipo compartido** si el ordenador lo usan más personas: así no se recuerda tu correo.
2. **Supervisor, Auditor y Administrador** tienen un segundo paso:
   - **La primera vez** aparece un **código QR**. Escanéalo con una aplicación autenticadora del móvil (Google Authenticator, Microsoft Authenticator, Aegis…) y escribe el código de 6 dígitos que te muestra.
   - **Los demás días** solo escribes el código que te enseña la aplicación del móvil.
   - Tienes 5 minutos y 3 intentos; un código no vale dos veces.
3. El **Técnico** entra solo con la contraseña.

**Si algo falla** el mensaje es siempre el mismo, para no dar pistas a nadie. Tras **5 fallos seguidos** la cuenta se bloquea **15 minutos**.

**La sesión caduca sola** (Supervisor y Auditor 15 min, Técnico 30 min, Administrador 10 min) y vuelve a la pantalla de acceso. Para salir antes, **Cerrar sesión** en el pie del menú (en pantallas pequeñas, el menú enseña solo los iconos y ese es el último).

**¿No tienes cuenta?** En la pantalla de acceso, **Registrarse**. La cuenta queda **pendiente** hasta que el Administrador la apruebe.

---

## 3. Supervisor

### 3.1 Panel del área

![Panel del área](manual/04_panel.png)

- **Cuatro indicadores**: sensores en rango, alarmas activas, **tareas abiertas de tu equipo** y lecturas válidas de las últimas 24 h.
- **Una tarjeta por sensor** de tu área con su valor, su estado (En rango, Aviso o Alarma, siempre también en texto), la tendencia de la última hora y la barra de umbrales. Se actualiza sola cada 5 segundos.
- **Pulsa una tarjeta** para abrir su histórico.
- **Alarmas y avisos del área** (Activas, Hoy, 7 días) y **Mi equipo**. El botón **+ Asignar tarea** lleva a «Equipo y tareas».

### 3.2 Histórico de sensores

Elige el sensor y el periodo (24 horas, 7 días, 30 días o fechas propias). Puedes **comparar** con otro sensor de la misma unidad. Verás mínimo, máximo y media, la gráfica con los umbrales y la tabla por horas. **Exportar CSV** guarda los datos en un archivo que abre Excel; cada exportación queda en el registro de auditoría.

### 3.3 Equipo y tareas

![Equipo y tareas](manual/06_equipo.png)

- **Técnicos de mi equipo**: los sensores que tiene asignados cada uno, sus tareas abiertas, su última actividad y si está **Disponible** u **Ocupado** (tiene alguna tarea en curso).
- **Tablero de tareas** en tres columnas: **Pendiente**, **En curso** y **Hecha**. La prioridad se ve por el color del borde y por texto (Alta, Media, Baja). En «Hecha» aparece la fecha de cierre y la incidencia asociada.
- **Nueva tarea** (a la derecha):
  1. Elige el **técnico** (solo aparecen los tuyos) y, si quieres, el **sensor** (solo los de tu área).
  2. Escribe un **título** y, si hace falta, una **descripción**.
  3. Elige la **prioridad** y la **fecha límite** (no puede ser anterior a hoy).
  4. Pulsa **Asignar tarea**. La tarea aparece en el tablero y en el turno del técnico, y queda registrada.

### 3.4 Alarmas

Lista de alarmas de tu área con el mismo filtro que el panel. En las que siguen **abiertas** aparece el botón **Reconocer**: indica que la has visto y la estás atendiendo. La alarma **se cierra sola** cuando el valor vuelve al rango. Si hace falta que alguien vaya a revisarla, crea una tarea desde «Equipo y tareas».

---

## 4. Técnico

### 4.1 Mi turno

![Mi turno](manual/07_turno.png)

- Si uno de tus sensores entra en **aviso o alarma**, aparece una **franja amarilla** arriba con el botón **Ver sensor**.
- **Tus sensores**: solo los que te ha asignado tu supervisor, con su valor, su estado y sus umbrales. Pulsa uno para ver su histórico.
- **Mis tareas**: prioridad, fecha límite y quién te la asignó.
  - **Empezar** la pasa a «En curso» y **Terminar**, a «Hecha».
  - **Registrar** abre el registro de incidencia con esa tarea ya elegida.
- **Gráfica de 7 días** de uno de tus sensores (un técnico consulta como mucho 7 días).
- **Acciones rápidas**: **Registrar incidencia** y **Registrar lectura manual**, y el resumen de tu actividad de hoy.

### 4.2 Registrar una incidencia o una lectura manual

![Registrar incidencia](manual/08_incidencia.png)

1. Comprueba el **sensor** y la **tarea relacionada** (vienen ya elegidos si entras desde una tarea).
2. Elige el **tipo**: **Inspección visual**, **Lectura manual** o **Anomalía**.
3. En una **lectura manual** escribe el **valor medido** (con coma o con punto). Debajo verás el valor del sistema, la diferencia y si está **dentro de la tolerancia** (±1 % del rango del sensor).
4. Escribe las **observaciones** y pulsa **Guardar incidencia**.

La aplicación comprueba los datos antes de enviarlos y el servidor los vuelve a comprobar: un valor fuera del rango físico del sensor no se guarda. La incidencia queda ligada al **sensor**, a la **tarea**, a **ti** y a tu **supervisor**, que la ve en «Equipo y tareas».

### 4.3 Mis incidencias e Histórico (7 días)

- **Mis incidencias**: todo lo que has registrado, lo más reciente primero, con el botón para registrar otra.
- **Histórico (7 días)**: el histórico de tus sensores, como el del Supervisor pero limitado a 7 días y sin exportar a CSV.

---

## 5. Auditor

### 5.1 Cumplimiento

![Cumplimiento](manual/10_cumplimiento.png)

- **Cinco indicadores**: cuentas con segundo factor, inicios de sesión fallidos, lecturas rechazadas, cambios de configuración e integridad del registro.
- **Disponibilidad del dato por área**: porcentaje de lecturas válidas de las últimas 24 horas. El Auditor ve datos agregados, no los valores en directo.
- **Exportar evidencias** guarda el registro de auditoría en un CSV firmado.

### 5.2 Registro de auditoría

![Registro de auditoría](manual/11_registro.png)

- Todos los eventos, con los nombres ocultos («Usuario n.º 12»). Se puede buscar por acción o recurso y filtrar por resultado.
- **Verificar de nuevo** comprueba la cadena: cada evento guarda la huella del anterior y, si alguien cambia o borra uno, la verificación dice cuál.
- **Exportar CSV firmado**: la firma permite comprobar después que nadie ha tocado el archivo. Cada exportación queda, a su vez, en el registro.

### 5.3 Histórico de sensores

El mismo histórico del Supervisor, con los sensores de las 9 áreas y sin exportar a CSV.

---

## 6. Administrador

### 6.1 Usuarios y roles

![Usuarios y roles](manual/12_usuarios.png)

- **Solicitudes pendientes**: las cuentas que se han registrado. **Aprobar** las activa; **Rechazar** pide el motivo.
- **Vínculos Supervisor → Técnicos** de cada área.
- **Cuentas**: se filtran por rol o por nombre. **+ Nueva cuenta** crea una y **Editar** cambia el rol, el área, el supervisor o el estado (activa o bloqueada). Los dos piden otra vez tu **código de 6 dígitos**.

### 6.2 Sensores y umbrales

![Sensores y umbrales](manual/13_sensores.png)

1. Pulsa un sensor de la tabla.
2. Cambia los umbrales y escribe el **motivo** (10 caracteres como mínimo).
3. Pulsa **Guardar cambios** y escribe tu código de 6 dígitos. El cambio aparece en el historial del sensor y en el registro de auditoría.

**+ Alta de sensor** añade uno nuevo.

### 6.3 Mi actividad

Tus propios eventos en el registro de auditoría. Verificar la cadena y exportarla es cosa del Auditor.

### 6.4 Control de acceso

También lo tienen la **Supervisora de A9** (seguridad), en su menú «SEGURIDAD», y el **Auditor**, que solo mira.

![Control de acceso](manual/14_control_acceso.png)

- La imagen es la de la cámara **CAM-01**, que apunta a la entrada de la central: arriba, la cámara y la hora; abajo, su posición y el estado de la barrera. Si un coche espera delante de la barrera bajada, sale **VEHÍCULO ESPERANDO**.
- Las **flechas** giran e inclinan la cámara; **●** la vuelve a su sitio; **+** y **−** acercan y alejan.
- **Subir barrera** la levanta y el semáforo se pone en verde; baja sola a los 20 segundos o con **Bajar barrera**.
- Si el sensor XT-905 detecta a alguien sin identificar, la imagen lo marca con un recuadro rojo.
- A la derecha, los **últimos movimientos** (quién y a qué hora). Todos quedan también en el registro de auditoría; el Auditor los ve con los nombres ocultos.

---

## 7. Problemas frecuentes

| Qué pasa | Qué hacer |
|---|---|
| «Correo o contraseña incorrectos, o cuenta no disponible» | Revisa el correo (sin tildes) y la contraseña. Si fallas 5 veces, espera 15 minutos. Si acabas de registrarte, la cuenta está pendiente de aprobación |
| El código de 6 dígitos no vale | Comprueba que la hora del móvil es automática. Escribe el código que se ve en ese momento, no uno anterior |
| «No tienes permiso para esta operación» | Estás intentando ver o cambiar algo que no es de tu área o de tu equipo. Es el comportamiento esperado |
| No me salen sensores en «Mi turno» | Tu supervisor todavía no te ha asignado sensores |
| «No se puede conectar con el servidor» | Cierra la aplicación y vuelve a abrirla. Todo funciona en tu equipo, sin red |
| La sesión se cierra sola | Ha caducado por inactividad. Vuelve a entrar |
