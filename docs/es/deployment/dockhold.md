# ¿Cómo implemento una aplicación Nexy en Dockhold?

Utilice el Dockerfile de [Despliegue](README.md#docker) con dos cambios, configure `useWorkers`, envíe el proyecto a GitHub y cree la aplicación desde el repositorio. Dockhold crea la imagen y la muestra en una URL HTTPS.

## Prepare el archivo Docker

Dockhold construye `Dockerfile` en la raíz del repositorio y no inicia el contenedor como raíz. Cuando se ejecuta `nx start`, Nexy escribe en `__nexy__/` y crea una carpeta `.nexy` en el directorio de inicio, por lo que otro usuario debe poder escribir en ambas. Realice dos cambios en el Dockerfile desde [Implementar](README.md#docker):

```dockerfile filename="archivo acoplable"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

Sin ellos, el servidor se detiene al iniciar con `PermissionError: [Errno 13] Permission denied: '/.nexy'`.

Dockhold establece `PORT` y el comando de inicio del Dockerfile lo lee.

## Establecer el número de trabajadores

`nx start` ejecuta un proceso por CPU de la máquina de forma predeterminada. En un contenedor, ese es el recuento de CPU del host, no el porcentaje asignado a la aplicación, y cada proceso carga la aplicación completa. Establezca el número en `nexyconfig.py`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

Sube cuando le des más memoria a la aplicación.

## Crea la aplicación

Empuje el proyecto con `Dockerfile`, `uv.lock` y `package-lock.json`. Luego abra el formulario de implementación con el repositorio completo, revise los campos y cree la aplicación:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

Los archivos escritos en tiempo de ejecución no sobreviven a una implementación. Consulta [almacenamiento de aplicaciones](https://dockhold.eu/docs/concepts/app-storage) para conservarlas.

## Verifique el despliegue

Antes de enviar, cree la imagen y ejecútela como un usuario que no sea root:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

Abra `http://localhost:8000/`. La página debe responder 200 e incluir su hoja de estilo y etiquetas de script. Luego compárelo con la página en la URL de Dockhold.
