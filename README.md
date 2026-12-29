# ClaudeSiempre y tres skills para Claude Code

**ClaudeSiempre** mantiene Claude Code abierto en su computador con Windows, sin ventanas, para usarlo desde el celular con Remote Control. Si se cierra o el equipo reinicia, vuelve solo.

Encima corren tres skills, que se llaman desde la conversación:

| Skill | Qué hace | Necesita |
|---|---|---|
| `@thinkbetween <problema>` | Claude, GPT y Gemini lo resuelven por separado, se critican y firman una sola conclusión | Python 3.9+, `claude` y `codex` con sesión iniciada, clave de la API de Gemini |
| `@newclaude [encargo]` | Resume la conversación, abre otra sesión que sigue donde iba y archiva la actual | ClaudeSiempre, o `claude remote-control` abierto |
| `@restartsuite` | Reinicia el computador y retoma la misma conversación al volver | ClaudeSiempre y permisos de administrador |

*ClaudeSiempre keeps `claude remote-control` running on Windows as a hidden scheduled task, so you can reach it from your phone. On top of it, three skills in Spanish: a three-model council, a session handoff, and a restart that resumes the same conversation.*

## Instalar

### Las skills

Dentro de Claude Code:

```
/plugin marketplace add eperezkingdom/claude-siempre
/plugin install siempre@siempre
```

Abra una conversación nueva y escriba `@thinkbetween`, `@newclaude` o `@restartsuite`. También sirven con barra: `/siempre:newclaude`.

Sin plugin: copie las carpetas de `skills/` a `~/.claude/skills/`.

### ClaudeSiempre

Es un programa aparte: el plugin no lo instala. @restartsuite lo necesita.

Necesita Windows 10 u 11 y Claude Code con la sesión iniciada. Abra `claude remote-control` a mano una vez en la carpeta donde va a trabajar, para aceptar lo que pregunte. Después, en una consola de administrador:

```powershell
git clone https://github.com/eperezkingdom/claude-siempre
cd claude-siempre
powershell -ExecutionPolicy Bypass -File claude-siempre\instala.ps1 -Carpeta "C:\ruta\de\trabajo"
```

Crea la tarea programada `ClaudeSiempre`, que arranca con el equipo, incluso antes de que alguien inicie sesión, y revisa cada minuto. El registro queda en `~/.claude/claude-siempre/registro.txt`. Para quitarla: `claude-siempre\instala.ps1 -Quitar`.

Mientras esté activa, quien entre a su cuenta de Claude puede dar órdenes en ese computador. Use verificación en dos pasos y revise el modo de permisos de Claude Code.

### @thinkbetween

Defina la clave y el modelo de Gemini:

```powershell
setx GEMINI_API_KEY "su clave"
setx CONSEJO_GEMINI "el modelo de Gemini que use"
```

Los modelos de Claude y GPT son los que cada programa tenga por defecto. Se cambian con `CONSEJO_CLAUDE` y `CONSEJO_GPT`. Sin GPT funciona con `--sin-gpt`.

El problema que escriba se envía a Anthropic, OpenAI y Google. No ponga claves ni datos de clientes.

### @restartsuite

Instale antes ClaudeSiempre. Sepa que este comando:

- cierra los programas a la fuerza, y lo que no esté guardado se pierde;
- cambia dos valores en `HKLM\...\Policies\System` para que Windows entre a la cuenta y deje la pantalla bloqueada. ClaudeSiempre los borra a los 5 minutos de volver. Si su equipo ya tenía una política ahí, también se borra.

## Créditos

El método de `@thinkbetween` parte de [yogirk/agent-council](https://github.com/yogirk/agent-council) (MIT).

Proyecto independiente, sin relación con Anthropic, OpenAI ni Google. Licencia MIT.
