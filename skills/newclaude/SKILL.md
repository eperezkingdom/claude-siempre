---
name: newclaude
description: Úsalo cuando el usuario escriba «@newclaude» (con o sin encargo) para resumir la conversación, abrir otra sesión de Claude en el mismo equipo por Remote Control y archivar la actual.
---

# @newclaude: relevo de conversación

Funciona dentro de `claude remote-control`, el servicio que mantiene abierto **ClaudeSiempre**: la sesión nueva se abre en el mismo servicio, sin ventanas, y aparece en la lista del celular. No cierre ni reinicie ese servicio.

1. **Guarde lo pendiente.** Lleve lo que esté a medias a un punto seguro. Si algo en segundo plano depende de esta sesión, dígalo: se cierra con ella.
2. **Escriba el resumen** en `~/.claude/relevos/newclaude.md` (el anterior se copia antes con fecha). Máximo 80 líneas, sin claves ni datos de clientes:
   - el encargo, si escribió algo después de `@newclaude`, de primero;
   - en qué quedó el trabajo, con rutas exactas;
   - decisiones y correcciones del usuario, con sus palabras;
   - restricciones vigentes y pendientes.
3. **Id de esta sesión:** `get_session` (servidor `claude-code-remote`) sin argumentos. Anote `id` y `environment_id`.
   **Tareas programadas:** con `list_triggers` busque las que apuntan a esta sesión; dejarían de servir al archivarla. Escríbalas en `~/.claude/relevos/tareas.md` con id, hora y texto, y pida en el `prompt` que la nueva las cree para sí misma, borre las viejas y solo entonces archive.
4. **Cree la nueva** con `create_session`: el mismo `environment_id`, un `title` con fecha y tema, y este `prompt`:
   > El usuario pidió con @newclaude pasar a esta conversación. Lea ~/.claude/relevos/newclaude.md. Después espere 40 segundos y archive la conversación anterior, `<id>`, con archive_session; es la única que se cierra. Luego diga en máximo tres líneas dónde quedamos y qué sigue. Si el relevo trae un encargo, empiece por ese.

   No pase modelo, esfuerzo ni modo de permisos: los hereda.
5. **Compruebe** con `get_session` que la nueva quedó conectada. Si no, dígalo y no cierre nada.
6. **Responda en dos líneas** con el nombre de la nueva y termine el turno.

La vieja queda archivada, no borrada: se puede reabrir desde la lista.
