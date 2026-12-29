"""@thinkbetween: Claude, GPT y Gemini piensan el mismo problema, se critican y firman la conclusión.
Método tomado de yogirk/agent-council (MIT): respuestas independientes, revisión anónima y síntesis. Aquí se suma
que cada una corrija su postura y que firme u objete el borrador final.

  python consejo.py pensar <carpeta> [--sin-gpt]   lee problema.md; escribe r1_*.md (solas) y r2_*.md (tras leerse)
  python consejo.py firmar <carpeta> [--sin-gpt]   lee conclusion.md; escribe firma_*.md
  python consejo.py mesa <carpeta> [--sin-gpt]     conversación con nombres: la sesión escribe su turno en yo.md y GPT y
                                                   Gemini contestan; todo queda en acta.md. El primer turno es a ciegas.

Las voces salen como A, B y C, al azar; quién es quién queda en voces.json, que se mira solo al final.
--sin-gpt: si GPT no tiene cupo.

Necesita `claude` y `codex` con sesión iniciada. Gemini va por su API: GEMINI_API_KEY y CONSEJO_GEMINI (el modelo).
Opcionales: CONSEJO_CLAUDE y CONSEJO_GPT (modelos; si faltan, el que cada programa tenga por defecto) y
CONSEJO_GEMINI_URL (otro servicio compatible con la API de OpenAI).
"""
import glob, json, os, random, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HID = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
VACIA = Path(tempfile.gettempdir()) / 'consejo_vacia'
ESPERA = 600
SISTEMA = ('Usted es una de tres voces independientes que asesoran a quien pregunta. Responda en español claro, '
           'directo y sin relleno. No use herramientas ni archivos: razone con lo que trae el mensaje. No invente cifras; '
           'marque como «sin comprobar» todo dato que no venga en el problema.')

R1 = """{s}

# Problema
{p}

Dé su propia solución. Tome una posición; no reparta la respuesta entre varias opciones.
Máximo 500 palabras, con estos títulos:
## Qué haría
## Por qué
## Supuestos que, si fallan, cambian la respuesta
## Cómo puede salir mal
## Primer paso y cómo se mide
## Seguridad (alta, media o baja) y qué me haría cambiar de opinión"""

R2 = """{s}

# Problema
{p}

# Su respuesta anterior
{mia}

# Respuestas de las otras voces
{otras}

Critíquelas y revise la suya. Coincidir no es una meta: cambie solo si un argumento o un dato lo convence, y diga cuál.
Si todas coinciden, busque el error que podrían estar compartiendo. Máximo 500 palabras, con estos títulos:
## El fallo más serio de cada una
## Lo que tomo de ellas
## Lo que sostengo aunque no estén de acuerdo
## Mi solución corregida
## Qué dato hay que comprobar antes de ejecutar"""

FIRMA = """{s}

# Problema
{p}

# Su última postura
{mia}

# Conclusión propuesta para ejecutar
{c}

¿La firma? La primera línea debe ser exactamente FIRMO, FIRMO CON RESERVA u OBJETO.
Después, máximo 150 palabras: qué falla o falta y el cambio exacto que pide. No objete por estilo."""


def modelo(opcion, variable):
    return [opcion, os.environ[variable]] if os.environ.get(variable) else []


def claude(texto):
    env = {k: v for k, v in os.environ.items() if not k.startswith('ANTHROPIC_')
           and k not in ('CLAUDECODE', 'CLAUDE_CODE_SESSION_ID', 'CLAUDE_CODE_ENTRYPOINT')}
    r = subprocess.run([shutil.which('claude') or 'claude', '-p', *modelo('--model', 'CONSEJO_CLAUDE'), '--tools', '',
                        '--setting-sources', '', '--strict-mcp-config', '--no-session-persistence',
                        '--system-prompt', SISTEMA], input=texto, cwd=VACIA, env=env, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', timeout=ESPERA, creationflags=HID)
    if r.returncode or not r.stdout.strip():
        raise RuntimeError((r.stderr or r.stdout)[-300:])
    return r.stdout


def gpt(texto, *extra):
    exe = shutil.which('codex') or max(glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\OpenAI\Codex\bin\*\codex.exe')),
                                       key=os.path.getmtime, default='codex')
    fd, sale = tempfile.mkstemp(suffix='.md')
    os.close(fd)
    try:
        r = subprocess.run([exe, 'exec', '--skip-git-repo-check', '--sandbox', 'read-only', '--ephemeral',
                            *modelo('-m', 'CONSEJO_GPT'), *extra, '-o', sale, '-'], input=texto, cwd=VACIA, capture_output=True,
                           text=True, encoding='utf-8', errors='replace', timeout=ESPERA, creationflags=HID)
        o = Path(sale).read_text(encoding='utf-8', errors='replace')
        if r.returncode or not o.strip():
            raise RuntimeError((r.stderr or r.stdout)[-300:])
        return o
    finally:
        os.unlink(sale)


def gemini(texto):
    url = os.environ.get('CONSEJO_GEMINI_URL', 'https://generativelanguage.googleapis.com/v1beta/openai').rstrip('/')
    pide = urllib.request.Request(url + '/chat/completions', json.dumps({'model': os.environ['CONSEJO_GEMINI'],
                                  'messages': [{'role': 'user', 'content': texto}]}).encode(),
                                  {'Authorization': 'Bearer ' + os.environ['GEMINI_API_KEY'], 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(pide, timeout=ESPERA) as r:
            o = json.load(r)['choices'][0]['message']['content']
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{e.code} {e.read()[:200]!r}')
    if not (o and o.strip()):
        raise RuntimeError('respuesta vacía')
    return o


MESA = """Usted es {yo}. Está sentado a una mesa con {ellos}. Entre los tres deben resolver el encargo juntos.
Hable en español, como en una conversación de trabajo: por el nombre a los demás, conteste lo que le preguntaron,
defienda, ceda o combine ideas. No halague ni resuma lo dicho. Si algo no va a funcionar, dígalo y ponga algo mejor.
No invente cifras: marque «sin comprobar» lo que no tenga fuente.{web}

# Encargo
{p}

# Conversación hasta ahora
{acta}

# Su turno
{turno}"""
T1 = '''Es la primera ronda y nadie ha visto las ideas de los demás. Ponga sobre la mesa SU mejor propuesta (una sola, y otra de respaldo en
dos líneas). Máximo 450 palabras: qué es, por qué ahora, cuánto cuesta, qué la puede hacer fallar y cómo se comprueba pronto si sirve.'''
T2 = 'Conteste a los demás y haga avanzar la decisión. Máximo 300 palabras. Cierre con «Hoy votaría por: …» y una pregunta a alguien de la mesa.'


def mesa(d, p, sin_gpt):
    acta, mio = d / 'acta.md', (d / 'yo.md').read_text(encoding='utf-8').strip()
    hay = acta.read_text(encoding='utf-8') if acta.exists() else ''
    n = hay.count('\n# Ronda ') + 1
    orden = [x for x in (('gpt', 'gemini') if n % 2 else ('gemini', 'gpt')) if not (sin_gpt and x == 'gpt')]
    nom = {'gpt': 'GPT', 'gemini': 'Gemini'}
    def habla(q, texto, turno):
        extra = ('-c', 'web_search="live"') if q == 'gpt' else ()
        t = time.time()
        try:
            o = MOTOR[q](MESA.format(yo=nom[q], ellos=' y '.join(['Claude'] + [nom[x] for x in orden if x != q]), p=p,
                         acta=texto or '(nadie ha hablado)', turno=turno, web=' Puede buscar en la web; ponga el enlace.' if extra else ''), *extra).strip()
            print(f'  {nom[q]}: {time.time() - t:.0f} s', flush=True)
        except Exception as e:
            o = f'(no pudo hablar: {type(e).__name__})'
            print(f'  {nom[q]} FALLÓ: {str(e)[:400]}', flush=True)
        return f'\n\n## {nom[q]}\n{o}'
    nuevo = f'\n# Ronda {n}\n\n## Claude\n{mio}'
    if n == 1:
        with ThreadPoolExecutor(2) as ex:
            nuevo += ''.join(ex.map(lambda q: habla(q, '', T1), orden))
    else:
        for q in orden:
            nuevo += habla(q, hay + nuevo, T2)
    acta.write_text(hay + nuevo + '\n', encoding='utf-8')
    (d / 'yo.md').unlink()


MOTOR = {'claude': claude, 'gpt': gpt, 'gemini': gemini}


def ronda(voces, textos):
    """Corre las voces a la vez; la que falla se informa y no detiene a las demás."""
    def una(letra):
        t = time.time()
        try:
            return letra, MOTOR[voces[letra]](textos[letra]).strip(), None, time.time() - t
        except Exception as e:
            return letra, None, f'{type(e).__name__}: {e}'[:400], time.time() - t
    ok = {}
    with ThreadPoolExecutor(3) as ex:
        for letra, o, error, s in ex.map(una, textos):
            print(f'  voz {letra}: ' + (f'lista, {s:.0f} s' if o else f'FALLÓ ({voces[letra]}), {error}'), flush=True)
            if o:
                ok[letra] = o
    return ok


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('pensar', 'firmar', 'mesa'):
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding='utf-8')
    VACIA.mkdir(exist_ok=True)
    d = Path(sys.argv[2])
    p = (d / 'problema.md').read_text(encoding='utf-8')
    lee = lambda n: (d / n).read_text(encoding='utf-8')

    if sys.argv[1] == 'mesa':
        return mesa(d, p, '--sin-gpt' in sys.argv)
    if sys.argv[1] == 'pensar':
        for viejo in [*d.glob('r[12]_*.md'), *d.glob('firma_*.md')]:
            viejo.unlink()
        nombres = ['claude', 'gemini'] + ([] if '--sin-gpt' in sys.argv else ['gpt'])
        random.shuffle(nombres)
        voces = dict(zip('ABC', nombres))
        (d / 'voces.json').write_text(json.dumps(voces), encoding='utf-8')
        print('Ronda 1, cada una por su lado')
        uno = ronda(voces, {v: R1.format(s=SISTEMA, p=p) for v in voces})
        for v, o in uno.items():
            (d / f'r1_{v}.md').write_text(o, encoding='utf-8')
        if len(uno) < 2:
            sys.exit('Menos de dos voces: no hay consejo.')
        print('Ronda 2, se leen y se corrigen')
        dos = ronda(voces, {v: R2.format(s=SISTEMA, p=p, mia=uno[v], otras='\n\n'.join(
            f'<voz_{x}>\n{o}\n</voz_{x}>' for x, o in uno.items() if x != v)) for v in uno})
        for v, o in dos.items():
            (d / f'r2_{v}.md').write_text(o, encoding='utf-8')
        if len(dos) < 2:
            sys.exit('Menos de dos voces terminaron la ronda 2.')
    else:
        acta = d / 'acta.md'  # si hubo mesa, firman GPT y Gemini con la conversación a la vista; Claude ya redactó
        voces = {'GPT': 'gpt', 'Gemini': 'gemini'} if acta.exists() else json.loads(lee('voces.json'))
        if '--sin-gpt' in sys.argv:
            voces = {v: n for v, n in voces.items() if n != 'gpt'}
        for viejo in d.glob('firma_*.md'):
            viejo.unlink()
        c = lee('conclusion.md')
        print('Firma')
        postura = {v: f'Usted es {v}. Conversación completa:\n' + lee('acta.md') for v in voces} if acta.exists() else {v: next((lee(f) for f in (f'r2_{v}.md', f'r1_{v}.md') if (d / f).exists()), None) for v in voces}
        ok = ronda(voces, {v: FIRMA.format(s=SISTEMA, p=p, mia=m, c=c) for v, m in postura.items() if m})
        for v, o in ok.items():
            (d / f'firma_{v}.md').write_text(o, encoding='utf-8')
            print(f'  voz {v}: {o.splitlines()[0]}')


if __name__ == '__main__':
    main()
