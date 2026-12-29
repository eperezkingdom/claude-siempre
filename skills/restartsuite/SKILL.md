---
name: restartsuite
description: Úsalo cuando el usuario escriba «@restartsuite» (solo o con encargo) para reiniciar un computador con Windows, que vuelva solo y retome la misma conversación. Con «@restartsuite seguir», solo retoma desde el relevo, sin reiniciar.
---

# @restartsuite: reiniciar y seguir donde íbamos

Con **seguir**: lea `relevo.md` y `registro.txt` en `~/.claude/claude-siempre/`, compruebe que todo volvió y continúe. No reinicie.

1. **Momento.** Escribir `@restartsuite` ya es la autorización. Si corre una copia, una publicación o un trabajo largo, espere a que termine.
2. **Guarde** lo pendiente. Avise si se pierde algo sin guardar en programas abiertos: Windows los cierra a la fuerza.
3. **Relevo** en `~/.claude/claude-siempre/relevo.md`: encargo, en qué quedó, decisiones con las palabras del usuario, restricciones y pendientes.
4. **Id** con `get_session` (servidor `claude-code-remote`). Ensayo: `powershell -ExecutionPolicy Bypass -File <esta carpeta>/reinicia.ps1 -Sesion <id> -Ensayo` debe decir «listo para reiniciar».
5. **Despertador:** `send_later` a 12 minutos: «Volvió el reinicio de @restartsuite: leer ~/.claude/claude-siempre/relevo.md y registro.txt, comprobar, contarle al usuario en dos líneas y seguir».
6. **Diga en dos líneas** qué va a pasar y corra el mismo comando sin `-Ensayo` como último paso del turno.

## Cómo vuelve
- **ClaudeSiempre** (`claude-siempre.ps1`) corre como tarea programada al arrancar el equipo. Lee `~/.claude/claude-siempre/pendiente.json` (menos de 4 horas) y retoma la conversación con `claude remote-control --session-id`. Si no engancha, abre el servicio normal.
- `shutdown /g` hace que Windows entre a la cuenta y deje la pantalla bloqueada. No se guarda ninguna contraseña. ClaudeSiempre retira ese permiso a los 5 minutos.
- Si Windows no entra solo, los programas que necesitan la sesión iniciada siguen cerrados hasta que alguien escriba el PIN: dígalo enseguida.
