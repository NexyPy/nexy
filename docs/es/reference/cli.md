# CLI

El binario es `nx` (también instalado como `nexy`). `uvx nexy new` crea un proyecto (`uvx` viene con uv). Ejecute todos los demás comandos dentro del entorno virtual del proyecto, o mediante `uv run`, por ejemplo `uv run nexy dev`: ahí es donde están sus propios paquetes.

## Comandos

| Comando | Alias | que hace |
|---|---|---|
| `nx dev` | `nx d` | servidor de desarrollo: compilar al cambiar, Vite, HMR |
| `nx start` | `nx s` | servidor de producción en la salida compilada |
| `nx build` | `nx b` | construcción de producción |
| `nx new` | `nx n` | armar un proyecto |
| `nx init` | `nx i` | agregar Nexy a un proyecto existente |
| `nx add` | - | agregue un componente de interfaz de usuario, un módulo de registro como `@acme/auth`, una URL o una plataforma como `vercel` |
| `nx publish` | - | validar un módulo y publicar una versión en el registro |
| `nx migrate` | `nx m` | crear o aplicar migraciones de bases de datos con Alembic o Aerich |
| `nx check` | `nx c` | verificación de tipo: mypy en Python, `tsc` en TypeScript |
| `nx format` | `nx f` | formato Python (ruff), JS/TS (más bonito), archivos `.nexy` |
| `nx test` | - | ejecutar pytest; `--client` agrega vitest |
| `nx routes` | - | enumerar rutas de aplicaciones, métodos HTTP, rutas y archivos fuente |
| `nx stats` | - | muestra descargas públicas de PyPI y cifras GitHub para Nexy |
| `nx telemetry` | - | mostrar, deshabilitar o habilitar eventos CLI anónimos (`status`, `disable`, `enable`) |
| `nx skills` | - | agregar o actualizar las habilidades, `AGENTS.md` y `CLAUDE.md` para agentes de codificación |

## `nx routes`

Enumera las rutas de la aplicación, sus métodos HTTP, rutas y archivos fuente en una tabla. Las rutas están ordenadas por camino. La ruta del favicon del marco está excluida.

Ejecútelo dentro del entorno del proyecto:

```bash
nx routes
```

Si no se encuentran rutas de aplicación, imprime `No routes found.`.

## `nx stats`

```bash
nx stats
nx stats --refresh
nx stats --json
```

Imprime dos grupos de personajes públicos, cada uno con la hora en que fue recuperado. El primero proviene de [PyPI Stats](https://pypistats.org/packages/nexy): las descargas del paquete `nexy` del último día, semana, mes y 180 días, excluidos los mirrors. El segundo proviene de la API GitHub: las estrellas, bifurcaciones y problemas abiertos y solicitudes de extracción de `NexyPy/nexy`. Las solicitudes no contienen credenciales ni nada sobre su proyecto, y expiran después de 3 segundos.

Las cifras se almacenan en caché durante una hora en `~/.nexy/stats.json`, por lo que las llamadas repetidas no llegan a las API públicas nuevamente (GitHub permite 60 solicitudes por hora sin un token). Cuando no se puede acceder a una fuente, el comando imprime sus últimas cifras almacenadas en caché con el motivo, o una línea simple que dice que la fuente no está disponible, y aún imprime la otra fuente. Sale con el código 1 sólo cuando ninguna fuente tiene ninguna cifra, ni siquiera una almacenada en caché.

Ninguna fuente publica descargas por país y el comando no las adivina. Las descargas por versión necesitan una fuente autenticada: consulte el [panel de ClickPy](https://clickpy.clickhouse.com/dashboard/nexy). `nx stats` no es [telemetría](../guides/telemetry.md): solo lee los recuentos de repositorios y descargas públicas.

## `nx telemetry`

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`status` imprime `enabled` o `disabled`. `disable` y `enable` mantienen la elección en `~/.nexy/telemetry.json`. Consulte [Telemetría](../guides/telemetry.md) para saber qué se registra y cómo excluirse con una variable de entorno.

## `nx add` con un módulo

Un argumento con espacio de nombres como `@acme/auth` o `@acme/auth@1.2.0` instala una versión del registro del módulo en lugar de un componente de la interfaz de usuario. Comprueba la suma de comprobación y la compatibilidad, escribe sólo los archivos que declara el módulo, instala sus dependencias y aplica sus ganchos de configuración. La instalación está registrada en `.nexy/modules.json`. Las migraciones se ejecutan únicamente con `--migrate`. Consulte [Instalar módulos](../guides/install-modules.md) para obtener actualizaciones, pines y configuraciones de confianza.

## `nx publish`

Ejecute `nx publish` desde un directorio de módulo con un `nx.toml` válido, un token de registro y todos los archivos declarados. El comando archiva `nx.toml` y los archivos declarados, los publica en el registro e imprime el nombre, la versión y la suma de comprobación SHA-256 de la versión. Un par de nombre y versión no se puede publicar dos veces. El token se lee desde `NEXY_REGISTRY_TOKEN` o `~/.config/nexy/registry-token` y nunca se imprime. Consulte [Publicar módulos](../guides/publish-modules.md) para conocer las opciones de manifiesto, simulacros y registro.

## Banderas

| Comando | Bandera | Predeterminado |
|---|---|---|
| `dev`, `start` | `--port` | `usePort`, `3000` |
| `dev`, `start` | `--host` | `useHost`, `0.0.0.0` |
| `dev`, `start` | `--open`, `-o` | desactivado: abra el navegador en la dirección local una vez que el servidor responda |
| `build` | `--check` | off: ejecuta ruff y mypy después de la compilación. |
| `format` | `--check` | apagado - informar en lugar de reescribir |
| `test` | `--client` | off - también ejecuta vitest en lugar de pytest solo |
| `test` | `--no-server` | activado: omita pytest cuando solo desee pruebas de clientes |
| `new` | `--template`, `-t` | ninguno: clonar una plantilla registrada sin indicaciones |
| `new` | `--no-agents` | agentes en - omitir `AGENTS.md` y las habilidades del agente |
| `add` | `--ui`, `--url` | off: fuerza un nombre de registro o una URL cuando es ambiguo |
| `add` | `--all`, `-a` | desactivado: agrega todos los componentes del registro |
| `add` | `--sha256` | ninguno: resumen esperado de un componente remoto; un desajuste aborta |
| `add` | `--migrate` | off: ejecuta las migraciones que declara un módulo de registro |
| `publish` | `--dry-run` | desactivado: validar y archivar sin cargar |
| `publish` | `--registry` | `https://registry.nexypy.dev`: registro para publicar |
| `stats` | `--refresh` | desactivado: ignora el caché de una hora y recupera las cifras nuevamente |
| `stats` | `--json` | desactivado: imprime las figuras como un objeto JSON |
| `migrate` | `--init` | desactivado: escribe la configuración Alembic o Aerich |
| `migrate` | `--upgrade`, `-u` | desactivado: aplica las migraciones en lugar de escribir una nueva |
| `migrate` | `--message`, `-m` | vacío: nombre de la nueva revisión |

## Salida

Los pasos largos (instalar paquetes, compilar, agrupar) muestran una rueda giratoria con el tiempo transcurrido y la última línea que imprimió el comando, luego dejan una línea atrás, como lo hace uv: `Synced .venv with uv in 1.4s`. Un grupo de pasos (las instalaciones de `nx new`) también muestra una barra de progreso y el número de pasos finalizados, `2/5`. Un paso fallido es una línea `error:` con su causa, `cause: exit 1 after 2.1s`, seguida de las últimas líneas de la salida del comando en lugar de ocultarla. Algo para mirar dice `warning: ...` y qué hacer a continuación `hint: ...`. Los registros de desarrollo leen `GET » /about 200 in 12ms` para solicitudes y `vite » ...` para Vite.

## Errores mientras se ejecuta `nx dev`

Guardar un archivo roto nunca detiene el servidor. Se informa un archivo `.py` con un error de sintaxis con su archivo y línea, y el servidor continúa entregando la última versión funcional hasta que lo solucione:

```text
  nexy » error  src/routes/users.py:3
  SyntaxError: invalid syntax

    1 | import json
    2 |
  > 3 | def GET(:
                ^
    4 |     x = 1
    5 |     return {"v": 2}

  Fix it and save: the server keeps its last working version.
```

Un archivo que se analiza pero falla cuando se carga la aplicación (una importación faltante, un error a nivel de módulo) se informa de la misma manera y `nx dev` espera su siguiente guardado; no se sirve nada hasta que la aplicación se carga nuevamente. Un guardado válido lee `nexy » update <file>` mientras el servidor se recarga. Los archivos Markdown fuera de `src/routes`, como `README.md`, no son páginas y no activan nada. `nx start` es más estricto: sale con el código 1 y no comienza nada si no se puede cargar un archivo de ruta o si `nx build` aún no ha creado el proyecto.

## Preguntas de `nx new`

`nx new` pregunta, en este orden: enrutador basado en archivos, tipo de proyecto (web o API), enrutamiento del lado del cliente, marco del cliente, cómo diseñar la aplicación, alias de importación, ORM, base de datos y URL de la base de datos. Cada opción tiene una breve descripción y la actual está resaltada. Las preguntas que no se aplican se omiten (un proyecto API no tiene marco ni estilo; al elegir **Sin base de datos**, el ORM omite la base de datos y la URL). Moverse con las teclas de flecha (o `j`/`k`, o un número), confirmar con `enter`, volver a la pregunta anterior con la tecla de flecha izquierda o `esc`, salir con `ctrl+c`.

| Pregunta | Opciones |
|---|---|
| Importar alias | `@` (`@/components/...` apunta a `src/`), u otro prefijo como `~` o `#app` |
| Estilo | Tailwind CSS, UnoCSS, Vanilla CSS, Otro (sin herramienta CSS, la misma hoja de estilo simple que Vanilla) |
| ORM | SQLModel, SQLAlchemy, Tortoise-ORM, Sin base de datos |
| Base de datos (con un ORM) | SQLite, PostgreSQL, Neon, MySQL/MariaDB, Otros (escribes la URL) |

El controlador de base de datos para el ORM elegido se instala con él (`psycopg`, `pymysql`, `asyncpg` o `aiomysql`), y la URL se escribe en `.env`.

Antes de instalar paquetes, `nx new` verifica la conexión. Sin uno, omite las instalaciones y le indica que ejecute `uv sync` y la instalación de su administrador de paquetes más tarde. Con uno, imprime la latencia y la velocidad de descarga, y avisa cuando la conexión es lenta (más de 400 ms o menos de 100 KB/s). Cada línea de instalación nombra la herramienta y la carpeta que llena, por ejemplo `pnpm install node_modules` o `uv sync .venv`.

## Qué crean `dev`, `build` y `start`

Antes de ejecutarse, los tres comandos crean un `__init__.py` vacío en `src/` y en cada carpeta debajo que contenga un archivo `.py` o `.nexy`, por lo que una ruta como `src/routes/users.py` se importa de la misma manera en todos ellos. Los archivos existentes nunca se modifican y `nx dev` vuelve a hacer lo mismo cuando agrega una carpeta. El código de bytes Python va a `__nexy__/__pycache__`, por lo que no aparece ninguna carpeta `__pycache__` junto a tus fuentes.

## Idioma

La línea de comando habla inglés, chino, hindi, español, portugués, francés, alemán, japonés, ruso, coreano, indonesio y árabe. Utiliza el primero de estos que admite:

1. la variable de entorno `NEXY_LANG` (`NEXY_LANG=ja nx dev`);
2. las variables locales de su shell (`LC_ALL`, `LC_MESSAGES`, `LANG`, luego `LANGUAGE`);
3. el idioma de su sistema operativo.

Todo lo demás es inglés, al igual que cualquier mensaje que un idioma no tenga todavía. Sólo lo que `nx` imprime se traduce: los errores del compilador, los rastreos y el resultado de las herramientas que ejecuta permanecen como están. Las traducciones aún no han sido revisadas por hablantes nativos: las correcciones son bienvenidas como solicitudes de extracción a `nexy/modules/i18n/<language>.json`.

## Comportamiento de construcción

`nx build` compila las rutas y luego agrupa el cliente cuando `useVite` está activado.

> [!NOTE]
> no hay ninguna bandera `--static`. El alojamiento estático es una opción de implementación, no un modo de compilación; consulte [Implementar](../deployment/README.md).

## Trabajando en Nexy

Dentro de este repositorio las puertas son:

```bash
python scripts/verify.py             # lint, format, typecheck, tests
python scripts/audit_dependencies.py # supply-chain audit against the lock
```

## Próximos pasos

- [Empezando](../getting-started/quick-start.md): primer proyecto
- [Probando](../guides/testing.md): qué `nx test` ejecuta
- [Implementar](../deployment/README.md): `build` y `start` en producción
